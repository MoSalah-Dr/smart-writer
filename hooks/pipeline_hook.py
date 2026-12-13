#!/usr/bin/env python3
"""Hook script for the smart-writer plugin. Reads a hook event on stdin, prints at most one note.

Two events, both wired in hooks.json:

  PostToolUse (Edit / Write / MultiEdit)
      When Claude has just edited something that looks like a manuscript draft, run style_lint.py
      on it and report the flag count. This is the "run the linter after each section" step of the
      pipeline, done automatically instead of being remembered.

  Stop
      When a turn ends, if the manuscript still carries unresolved markers, say so. Markers pass
      into the formatted output as literal text, so leaving one in at submission is a real mistake.

**This hook never blocks anything and never fails loudly.** Every path exits 0, and anything
unexpected exits silently: a hook that interrupts the work it is meant to help is worse than no
hook. It writes nothing except style-report.md, by way of the linter.

Python must be on PATH for the hook to run at all, which the plugin already requires.
"""

import json
import os
import re
import subprocess
import sys

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINTER = os.path.join(PLUGIN_ROOT, "skills", "academic-writing", "scripts", "style_lint.py")

# Files that live beside a draft but are not the draft.
NOT_DRAFTS = {
    "readme.md", "notes.md", "style-report.md", "review.md", "citation-review.md",
    "verify-report.md", "citation-log.md", "changes-for-approval.md", "draft.previous.md",
    "claude.md", "memory.md", "changelog.md", "contributing.md", "license.md",
    # Written beside the draft by the writer and the orchestrator. Both can carry markers and
    # headings, so without this the hook would lint the spine over the draft's style-report.md,
    # and the Stop check would count markers in the skeleton instead of the draft.
    "story-spine.md", "story-skeleton.md",
    # The writer's record of the pages it read while drafting. It quotes sentences from the draft,
    # so without this the hook would lint it as a second manuscript.
    "sources-seen.md",
    # The writer's record of this study's design and findings, written before a Discussion. It is
    # full of markers, headings and the author's own numbers, so the hook must not read it as a
    # second manuscript.
    "study-ledger.md",
}

MANUSCRIPT = re.compile(
    r"^#{1,2}\s+(introduction|methods|materials and methods|results|discussion|"
    r"conclusions?|abstract|limitations)\b", re.I | re.M)
MARKER = re.compile(r"\b(AUTHOR-INPUT|NEEDS-CITATION|NO-SOURCE|DISPUTED)\b")


DEBUG = bool(os.environ.get("SMART_WRITER_HOOK_DEBUG"))


def grumble(what, exc):
    """Say nothing unless SMART_WRITER_HOOK_DEBUG is set. Silence is the default for a reason,
    but a hook that can never explain itself is one you cannot fix: during development this hook
    did nothing at all for two runs because a UTF-8 BOM on stdin broke the JSON parse."""
    if DEBUG:
        sys.stderr.write("smart-writer hook: %s: %s\n" % (what, exc))


def read_event():
    try:
        raw = sys.stdin.read() or ""
        # Strip a BOM and any leading whitespace: some Windows producers prepend one, and
        # json.loads rejects it.
        return json.loads(raw.lstrip("﻿\r\n \t") or "{}")
    except Exception as exc:
        grumble("could not parse the event on stdin", exc)
        return {}


def under(folder, full):
    """True if `full` is inside `folder`.

    Not a string prefix: `os.path.commonprefix` is textual, so a draft in a sibling folder whose
    name merely starts with the plugin folder's name (`smart-writer-tests` beside `smart-writer`)
    read as one of the plugin's own files and was silently never linted.
    """
    try:
        folder = os.path.normcase(os.path.abspath(folder)).rstrip("\\/")
        full = os.path.normcase(os.path.abspath(full))
        return full == folder or full.startswith(folder + os.sep)
    except Exception:
        return False


def inside_a_plugin(full):
    """True if the file sits in a plugin's own source tree.

    `PLUGIN_ROOT` only covers the copy this hook runs from, which is the installed one. A plugin
    being developed is a second checkout somewhere else, and its agents and skills discuss the
    markers in prose — so `MARKER` matches them and the hook would lint a plugin's own
    documentation as a manuscript, writing style-report.md into the repository. Walking up for
    `.claude-plugin` catches every copy, installed or not.
    """
    folder = os.path.dirname(full)
    while True:
        if os.path.isdir(os.path.join(folder, ".claude-plugin")):
            return True
        parent = os.path.dirname(folder)
        if parent == folder:
            return False
        folder = parent


def looks_like_a_draft(path):
    """A .md outside the plugin, not a report, whose text reads like a manuscript."""
    try:
        if not path or not path.lower().endswith(".md"):
            return None
        full = os.path.abspath(path)
        if not os.path.isfile(full):
            return None
        if os.path.basename(full).lower() in NOT_DRAFTS:
            return None
        if under(PLUGIN_ROOT, full):
            return None                                   # the plugin's own files
        if inside_a_plugin(full):
            return None                                   # any other plugin's source tree
        with open(full, "r", encoding="utf-8", errors="replace") as handle:
            text = handle.read(200000)
        if MANUSCRIPT.search(text) or "[@" in text or MARKER.search(text):
            return text
        return None
    except Exception as exc:
        grumble("could not inspect %s" % path, exc)
        return None


def on_edit(event):
    path = (event.get("tool_input") or {}).get("file_path")
    if looks_like_a_draft(path) is None or not os.path.isfile(LINTER):
        return
    try:
        done = subprocess.run([sys.executable, LINTER, path, "--quiet"],
                              capture_output=True, text=True, timeout=15)
    except Exception as exc:
        grumble("could not run the linter", exc)
        return
    out = done.stdout or ""
    notes = re.search(r"NOTE-TO-SELF TEXT\s+(\d+)", out)
    total = re.search(r"(\d+) flags in total", out)
    if notes:
        print("smart-writer: %s contains %s unmarked note-to-self sentence(s) — workflow text "
              "that no marker count catches and that would reach a journal as written. The first "
              "section of style-report.md names them. Delete each or put it behind a marker."
              % (os.path.basename(path), notes.group(1)))
    if total:
        print("smart-writer: style_lint found %s flags in %s. See style-report.md beside it; "
              "apart from the note-to-self section, treat each as a place to look, not an order."
              % (total.group(1), os.path.basename(path)))
    elif "nothing flagged" in (done.stdout or ""):
        print("smart-writer: style_lint found nothing to flag in %s." % os.path.basename(path))


def on_stop(event):
    folder = event.get("cwd") or os.getcwd()
    best, newest = None, -1.0
    try:
        for name in os.listdir(folder):
            full = os.path.join(folder, name)
            text = looks_like_a_draft(full)
            if text is None:
                continue
            stamp = os.path.getmtime(full)
            if stamp > newest:
                best, newest = (full, text), stamp
    except Exception:
        return
    if not best:
        return

    path, text = best
    counts = {}
    for name in ("AUTHOR-INPUT", "NEEDS-CITATION", "NO-SOURCE", "DISPUTED"):
        found = len(re.findall(r"\b%s\b" % name, text))
        if found:
            counts[name] = found
    if not counts:
        return
    listed = ", ".join("%s x%d" % (k, v) for k, v in sorted(counts.items()))
    print("smart-writer: %s still carries unresolved markers (%s). They pass into the formatted "
          "output as literal text. NEEDS-CITATION is the citation layer's; AUTHOR-INPUT and "
          "NO-SOURCE are the author's." % (os.path.basename(path), listed))
    if counts.get("DISPUTED"):
        print("smart-writer: %d of those are DISPUTED — a sentence that evidence contradicts, or "
              "that claims more than its own citations carry. Only the author clears one: no agent "
              "may remove it, and rewording the sentence beneath it to make the marker look stale "
              "is the failure it exists to prevent." % counts["DISPUTED"])


def main():
    event = read_event()
    name = event.get("hook_event_name") or event.get("hook_event") or ""
    try:
        if name == "PostToolUse":
            on_edit(event)
        elif name == "Stop":
            on_stop(event)
        elif not name:
            grumble("the event carried no hook_event_name", event.keys())
    except Exception as exc:
        grumble("handling %s failed" % (name or "an event"), exc)
    return 0


if __name__ == "__main__":
    sys.exit(main())
