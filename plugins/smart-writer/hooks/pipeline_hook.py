#!/usr/bin/env python3
"""Hook script for the smart-writer plugin. Reads a hook event on stdin, prints at most one note.

Four events in hooks.json:

  PreToolUse (apply_patch)
      Deny patches from the three read-only Smart Writer roles.

  SessionStart
      Ensures the author's two personal style folders exist outside the plugin:
        - ~/Documents/Smart Writer/Papers Examples/   (papers by other authors; read first)
        - ~/Documents/Smart Writer/My Papers Style/   (the author's own past writing; read second)
      Each receives a starter README.md guide if none exists. A README this hook wrote in an
      earlier version is brought up to date; any other file is never touched. A folder an earlier
      version created as "papers examples" is renamed to "Papers Examples". If an old
      "style-examples" folder still holds samples, which the writer no longer reads, says so.

  PostToolUse (apply_patch)
      When Codex has just edited something that looks like a manuscript draft, run style_lint.py
      on it and report the flag count. This is the "run the linter after each section" step of the
      pipeline, done automatically instead of being remembered.

  Stop
      When a turn ends, if any project draft still carries unresolved markers, say so. Markers pass
      into the formatted output as literal text, so leaving one in at submission is a real mistake.

The other events are advisory. The parent must also check the paper before and after
read-only work because hook availability and other tools vary by client.

Python must be on PATH for the hook to run at all, which the plugin already requires.
"""

import contextlib
import io
import json
import os
import re
import shutil
import time
import subprocess
import sys

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINTER = os.path.join(PLUGIN_ROOT, "skills", "academic-writing", "scripts", "style_lint.py")

# Files that live beside a draft but are not the draft.
NOT_DRAFTS = {
    "readme.md", "notes.md", "style-report.md", "review.md", "citation-review.md",
    "verify-report.md", "citation-log.md", "changes-for-approval.md", "draft.previous.md",
    "agents.md", "claude.md", "memory.md", "changelog.md", "contributing.md", "license.md",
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
    # The paragraph-by-paragraph plan for one section, written by the writer and approved by the
    # author before any prose. It carries the section's name as a heading and quotes the ledger's
    # findings, so without this the hook would lint the plan over the draft's style-report.md.
    "section-plan.md",
}

# Folders beside a draft whose .md files are reports, never the manuscript.
NOT_DRAFT_DIRS = {
    # One report per paragraph per round, written by the citation-verifier on a scoped run. Each
    # quotes the paragraph it audits, so the hook would otherwise read every one as a manuscript.
    "paragraph-reports", ".smart-writer", "papers examples", "my papers style", "style-examples",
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
        raw = sys.stdin.buffer.read().decode("utf-8-sig")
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
        if (os.path.isdir(os.path.join(folder, ".claude-plugin")) or
                os.path.isfile(os.path.join(folder, "plugin.json"))):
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
        if not os.path.isfile(full) or os.path.islink(full):
            return None
        if os.path.basename(full).lower() in NOT_DRAFTS:
            return None
        if os.path.basename(os.path.dirname(full)).lower() in NOT_DRAFT_DIRS:
            return None
        if under(PLUGIN_ROOT, full):
            return None                                   # the plugin's own files
        if inside_a_plugin(full):
            return None                                   # any other plugin's source tree
        with open(full, "r", encoding="utf-8", errors="replace") as handle:
            text = handle.read()
        if MANUSCRIPT.search(text) or "[@" in text or MARKER.search(text):
            return text
        return None
    except Exception as exc:
        grumble("could not inspect %s" % path, exc)
        return None


PAPERS_EXAMPLES = "Papers Examples"
MY_PAPERS_STYLE = "My Papers Style"

PAPERS_EXAMPLES_README = """# Smart Writer — Papers Examples (journal models)

Place 3 to 5 published papers by **other authors** here: Q1 papers from your field whose prose,
structure and journal style you admire. The `writer` agent reads this folder first, before
`My Papers Style/`, for rhythm, section moves and field conventions — **patterns only, never
copying wording**.

Tips:
- Markdown (`.md`) or plain text (`.txt`) works best. PDFs convert badly: if you have both
  versions of a paper, the writer reads the text one.
- Put **your own** past papers and writing samples in the sibling `My Papers Style/` folder.
- This folder lives outside the plugin, so plugin updates never delete your files.
- To override journal models for one specific manuscript, place a `Papers Examples/` folder
  inside that paper's folder instead.
"""

MY_PAPERS_STYLE_README = """# Smart Writer — My Papers Style (your own voice)

Place 2 to 3 samples of **your own writing** here (past papers, thesis chapters, grant sections)
so the `writer` agent matches your personal scientific voice — sentence length, hedging strength,
active vs. passive preferences, UK/US spelling, and terminology habits (**patterns only, never
copying wording**). The writer reads this folder after `Papers Examples/`.

Tips:
- Markdown (`.md`) or plain text (`.txt`) works best.
- If a sample was co-authored, note that at the top of the file so the writer knows which style
  habits are yours.
- Put published papers by other authors in the sibling `Papers Examples/` folder.
- This folder lives outside the plugin, so plugin updates never delete your files.
- To override personal style samples for one specific manuscript, place a `My Papers Style/`
  folder inside that paper's folder instead.
"""

# The READMEs this hook wrote before 0.5.0, kept only to recognise them: a README that still
# matches one of these word for word was never edited by the author, so it may be replaced.
OLD_READMES = {
    PAPERS_EXAMPLES: ("""# Smart Writer — Papers Examples (Journal Models)

Place 3 to 5 published Q1 papers from your field here whose prose, structure, and journal style
you admire. The `writer` agent reads them for rhythm, section moves, and field conventions —
**patterns only, never copying wording**.

Tips:
- Markdown (`.md`) or plain text (`.txt`) works best (paste Introduction, Methods, and Discussion
  sections if you only have PDFs).
- Put **your own** past papers and writing samples in the sibling `My Papers Style/` folder.
- This folder lives outside the plugin, so plugin updates never delete your files.
- To override journal models for one specific manuscript, place a `papers examples/` folder
  inside that paper's folder instead.
""",),
    MY_PAPERS_STYLE: ("""# Smart Writer — My Papers Style (Your Personal Voice)

Place 2 to 3 samples of **your own writing** here (past papers, thesis chapters, grant sections)
so the `writer` agent matches your personal scientific voice — sentence length, hedging strength,
active vs. passive preferences, UK/US spelling, and terminology habits (**patterns only, never
copying wording**).

Tips:
- Markdown (`.md`) or plain text (`.txt`) works best.
- If a sample was co-authored, note that at the top of the file so the writer knows which style
  habits are yours.
- Put published Q1 journal model papers by other authors in the sibling `papers examples/` folder.
- This folder lives outside the plugin, so plugin updates never delete your files.
- To override personal style samples for one specific manuscript, place a `My Papers Style/`
  folder inside that paper's folder instead.
""",),
}


def read_text(path):
    try:
        with open(path, "r", encoding="utf-8", newline="") as handle:
            return handle.read().replace("\r\n", "\n")
    except Exception:
        return None


def on_session_start(event):
    base = os.environ.get("SMART_WRITER_BASE_DIR") or os.path.join(
        os.path.expanduser("~"), "Documents", "Smart Writer"
    )

    # Before 0.5.0 the first folder was "papers examples". Give it its new capitals, files and
    # all. Compare exact names: on Windows and macOS os.path.isdir ignores case, so it would say
    # the new folder already exists. If both names exist (a case-sensitive disk), leave both.
    try:
        names = os.listdir(base) if os.path.isdir(base) else []
        if PAPERS_EXAMPLES not in names and "papers examples" in names:
            os.rename(os.path.join(base, "papers examples"), os.path.join(base, PAPERS_EXAMPLES))
    except Exception as exc:
        grumble("could not rename the papers examples folder", exc)

    for folder_name, readme_text in (
        (PAPERS_EXAMPLES, PAPERS_EXAMPLES_README),
        (MY_PAPERS_STYLE, MY_PAPERS_STYLE_README),
    ):
        target = os.path.join(base, folder_name)
        try:
            os.makedirs(target, exist_ok=True)
            readme_path = os.path.join(target, "README.md")
            if os.path.islink(readme_path):
                continue
            if not os.path.exists(readme_path) or \
                    read_text(readme_path) in OLD_READMES[folder_name]:
                with open(readme_path, "w", encoding="utf-8") as handle:
                    handle.write(readme_text)
        except Exception as exc:
            grumble("could not initialize %s folder" % folder_name, exc)

    # The writer stopped reading "style-examples" in 0.5.0. Samples left there would be silently
    # ignored, so say so at each session start until they are moved.
    legacy = os.path.join(base, "style-examples")
    try:
        if os.path.isdir(legacy) and any(
                name.lower() != "readme.md" for name in os.listdir(legacy)):
            print("smart-writer: %s still holds style samples, but the writer no longer reads that "
                  "folder. Move papers by other authors into %s and the author's own writing into "
                  "%s, beside it." % (legacy, PAPERS_EXAMPLES + os.sep, MY_PAPERS_STYLE + os.sep))
    except Exception as exc:
        grumble("could not check the style-examples folder", exc)


def linked(path):
    # Python 3.11 has no isjunction. Skip all Windows reparse points.
    try:
        return os.path.islink(path) or bool(getattr(os.lstat(path), "st_file_attributes", 0) & 0x400)
    except OSError:
        return True


def skip_directory(path):
    name = os.path.basename(path).lower()
    return (name.startswith(".") or name in NOT_DRAFT_DIRS or
            name in {"node_modules", "__pycache__", "venv", "site-packages"} or
            linked(path) or os.path.isfile(os.path.join(path, "plugin.json")) or
            os.path.isdir(os.path.join(path, ".codex-plugin")))


def on_edit(event):
    data = event.get("tool_input") or {}
    cwd = os.path.realpath(event.get("cwd") or os.getcwd())
    names = re.findall(r"^\*\*\* (?:Add File|Update File|Move to): (.+)$",
                       data.get("command", ""), re.MULTILINE)
    if data.get("file_path"):
        names.append(data["file_path"])
    for name in dict.fromkeys(names):
        path = os.path.abspath(os.path.join(cwd, name.rstrip("\r")))
        if not under(cwd, path) or not under(cwd, os.path.realpath(path)) or linked(path):
            continue
        parent = os.path.dirname(path)
        while os.path.normcase(parent) != os.path.normcase(cwd):
            if skip_directory(parent) or parent == os.path.dirname(parent):
                break
            parent = os.path.dirname(parent)
        else:
            try:
                lint_draft(path, cwd)
            except OSError as exc:
                grumble("could not prepare style report", exc)
                print("smart-writer: could not save a style report for %s." % os.path.relpath(path, cwd))


def report_path(path):
    """Preserve the standard draft report. Keep other reports out of the draft scan."""
    folder, name = os.path.split(path)
    if name == "draft.md":
        return os.path.join(folder, "style-report.md")
    for child in (".smart-writer", "style-reports"):
        folder = os.path.join(folder, child)
        os.makedirs(folder, exist_ok=True)
        if linked(folder):
            raise OSError("linked report directory")
    return os.path.join(folder, name)


def safe_output(path):
    if not os.path.lexists(path):
        return True
    if linked(path) or not os.path.isfile(path) or os.stat(path).st_nlink != 1:
        return False
    with open(path, "rb") as handle:
        return handle.readline(64).rstrip() == b"# Style report" or os.stat(path).st_size == 0


def lint_draft(path, cwd):
    if looks_like_a_draft(path) is None:
        return
    label = os.path.relpath(path, cwd)
    report = report_path(path)
    if not safe_output(report):
        raise OSError("unsafe report path")
    relative = os.path.relpath(report, cwd)
    try:
        done = subprocess.run([sys.executable, LINTER, path, "--quiet", "--out", report],
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=15)
    except (OSError, subprocess.TimeoutExpired) as exc:
        grumble("could not run the linter", exc)
        print("smart-writer: style check did not finish for %s." % label)
        return
    out = done.stdout or ""
    notes = re.search(r"NOTE-TO-SELF TEXT\s+(\d+)", out)
    total = re.search(r"(\d+) flags in total", out)
    # style_lint exits with 1 when it successfully finds flags.
    if done.returncode not in (0, 1) or not (total or "nothing flagged" in out) or not os.path.isfile(report):
        grumble("style check failed", done.stderr)
        print("smart-writer: no verified style report for %s." % label)
        return
    if notes:
        print("smart-writer: %s contains %s unmarked note-to-self sentence(s). "
              "Review the first section of %s." % (label, notes.group(1), relative))
    if total:
        print("smart-writer: style_lint found %s flags in %s. See %s."
              % (total.group(1), label, relative))
    else:
        print("smart-writer: style_lint found nothing to flag in %s. See %s." % (label, relative))
    # Older single-manuscript workflows read style-report.md even for a named draft.
    folder = os.path.dirname(path)
    legacy = os.path.join(folder, "style-report.md")
    if report != legacy and safe_output(legacy) and not any(
            name != os.path.basename(path) and name.lower().endswith(".md")
            and looks_like_a_draft(os.path.join(folder, name)) is not None
            for name in os.listdir(folder)):
        shutil.copyfile(report, legacy)


def on_stop(event):
    folder = os.path.realpath(event.get("cwd") or os.getcwd())
    if inside_a_plugin(os.path.join(folder, "draft.md")):
        return
    # Leave time to emit a partial-scan warning before the 20-second hook timeout.
    deadline = time.monotonic() + 15
    errors = []
    for root, dirs, files in os.walk(folder, onerror=errors.append, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not skip_directory(os.path.join(root, d)))
        for name in sorted(files):
            if time.monotonic() >= deadline:
                print("smart-writer: marker scan incomplete. Check the remaining drafts manually.")
                return
            if not name.lower().endswith(".md"):
                continue
            path = os.path.join(root, name)
            if linked(path) or not under(folder, os.path.realpath(path)):
                continue
            text = looks_like_a_draft(path)
            if text is not None:
                report_markers(os.path.relpath(path, folder), text)
    if errors:
        print("smart-writer: marker scan incomplete. Some folders could not be read.")


def report_markers(path, text):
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
          "NO-SOURCE are the author's." % (path, listed))
    if counts.get("DISPUTED"):
        print("smart-writer: %d of those are DISPUTED — a sentence that evidence contradicts, or "
              "that claims more than its own citations carry. Only the author clears one: no agent "
              "may remove it, and rewording the sentence beneath it to make the marker look stale "
              "is the failure it exists to prevent." % counts["DISPUTED"])


def main():
    event = read_event()
    if isinstance(event, dict) and event.get('hook_event_name') == 'PreToolUse':
        if (event.get('tool_name') == 'apply_patch' and
                event.get('agent_type') in ('sw_reviewer', 'sw_citation_verifier', 'sw_abbreviation_checker')):
            print(json.dumps({'hookSpecificOutput': {
                'hookEventName': 'PreToolUse',
                'permissionDecision': 'deny',
                'permissionDecisionReason': 'Smart Writer read-only role. Return the report to the parent.'
            }}))
        return 0
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        dispatch(event)
    message = buf.getvalue().strip()
    if message:
        response = {"systemMessage": message}
        if event.get("hook_event_name") == "PostToolUse":
            response["hookSpecificOutput"] = {
                "hookEventName": "PostToolUse",
                "additionalContext": "Read the style check messages for each edited draft. Use its reported file path and check any failures before reviewing."
            }
        print(json.dumps(response))
    return 0


def dispatch(event):
    if not isinstance(event, dict):
        return
    name = event.get("hook_event_name") or event.get("hook_event") or ""
    try:
        if name == "SessionStart":
            on_session_start(event)
        elif name == "PostToolUse":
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
