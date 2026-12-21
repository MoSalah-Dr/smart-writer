#!/usr/bin/env python3
"""Antigravity lifecycle hook script for the smart-writer-for-gemini plugin.

Reads a camelCase protojson hook event from stdin and emits strict protojson on stdout.

Four events, all wired in the plugin-root hooks.json:

  SessionStart
      Ensures the user's two personal style folders exist outside the plugin:
        - ~/Documents/Smart Writer/Papers Examples/   (papers by other authors; read first)
        - ~/Documents/Smart Writer/My Papers Style/   (the author's own past writing; read second)
      Each receives a short starter README.md guide if none exists. A README this hook wrote in
      an earlier version is brought up to date; any other file is never touched. A folder an
      earlier version created as "papers examples" is renamed to "Papers Examples". If an old
      "style-examples" folder still holds samples, which the writer no longer reads, queues a
      notice for PreInvocation to relay (when the event carries an artifact directory).
      Emits {} on stdout.

  PostToolUse (edit_file | write_file)
      When the agent edits or writes a file that looks like a manuscript draft:
        1. Runs style_lint.py on it (writing style-report.md beside the draft).
        2. Counts unresolved pipeline markers (AUTHOR-INPUT, NEEDS-CITATION, NO-SOURCE, DISPUTED).
        3. Stores a one-shot summary in <artifactDirectoryPath>/scratch/.smart_writer_notice.json
           so PreInvocation can surface it cleanly without overwriting the tool's output.
      Emits {} on stdout.

  PreInvocation
      If a pending notice exists for this conversation in the scratch file, removes it
      (idempotent, fires once) and injects a single systemMessage with the lint & marker notice.
      Otherwise emits {} immediately.

  Stop
      Never blocks execution (always emits {"decision": "allow"}). If SMART_WRITER_HOOK_DEBUG
      is set, logs any unresolved markers in the newest draft in cwd to stderr.

**This hook never blocks anything and never fails loudly.** Every path exits 0 with valid
protojson so a hook issue never interrupts manuscript work.
"""

import json
import os
import re
import subprocess
import sys

PLUGIN_ROOT = os.environ.get("PLUGIN_ROOT") or os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
LINTER = os.path.join(
    PLUGIN_ROOT, "skills", "academic-writing", "scripts", "style_lint.py"
)

# Files that live beside a draft but are not the draft.
NOT_DRAFTS = {
    "readme.md",
    "notes.md",
    "style-report.md",
    "review.md",
    "citation-review.md",
    "verify-report.md",
    "citation-log.md",
    "changes-for-approval.md",
    "draft.previous.md",
    "claude.md",
    "gemini.md",
    "agents.md",
    "memory.md",
    "changelog.md",
    "contributing.md",
    "license.md",
    "third_party_notices.md",
    "story-spine.md",
    "story-skeleton.md",
    "sources-seen.md",
    "study-ledger.md",
}

PLUGIN_SENTINELS = (
    "plugin.json",
    ".claude-plugin",
    ".antigravity-plugin",
    ".gemini-plugin",
    "gemini-extension.json",
)

MANUSCRIPT = re.compile(
    r"^#{1,2}\s+(introduction|methods|materials and methods|results|discussion|"
    r"conclusions?|abstract|limitations)\b",
    re.I | re.M,
)
MARKER = re.compile(r"\b(AUTHOR-INPUT|NEEDS-CITATION|NO-SOURCE|DISPUTED)\b")

DEBUG = bool(os.environ.get("SMART_WRITER_HOOK_DEBUG"))


def grumble(what, exc):
    if DEBUG:
        sys.stderr.write("smart-writer-for-gemini hook: %s: %s\n" % (what, exc))


def emit(payload):
    sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def read_event():
    try:
        raw = sys.stdin.read() or ""
        return json.loads(raw.lstrip("\ufeff\r\n \t") or "{}")
    except Exception as exc:
        grumble("could not parse stdin event", exc)
        return {}


def under(folder, full):
    """True if `full` is inside `folder` (path-segment aware, not string prefix)."""
    try:
        folder = os.path.normcase(os.path.abspath(folder)).rstrip("\\/")
        full = os.path.normcase(os.path.abspath(full))
        return full == folder or full.startswith(folder + os.sep)
    except Exception:
        return False


def inside_a_plugin(full):
    """True if the file sits inside any plugin source tree (Antigravity, Gemini CLI, or Claude)."""
    folder = os.path.dirname(full)
    while True:
        for sentinel in PLUGIN_SENTINELS:
            if os.path.exists(os.path.join(folder, sentinel)):
                return True
        parent = os.path.dirname(folder)
        if parent == folder:
            return False
        folder = parent


def looks_like_a_draft(path):
    """Return draft text if `path` is a manuscript .md outside any plugin tree."""
    try:
        if not path or not path.lower().endswith(".md"):
            return None
        full = os.path.abspath(path)
        if not os.path.isfile(full):
            return None
        if os.path.basename(full).lower() in NOT_DRAFTS:
            return None
        if under(PLUGIN_ROOT, full) or inside_a_plugin(full):
            return None
        with open(full, "r", encoding="utf-8", errors="replace") as handle:
            text = handle.read(200000)
        if MANUSCRIPT.search(text) or "[@" in text or MARKER.search(text):
            return text
        return None
    except Exception as exc:
        grumble("could not inspect %s" % path, exc)
        return None


def notice_file_path(event):
    artifact_dir = event.get("artifactDirectoryPath") or ""
    if not artifact_dir:
        return None
    scratch_dir = os.path.join(artifact_dir, "scratch")
    return os.path.join(scratch_dir, ".smart_writer_notice.json")


def save_pending_notice(event, message):
    path = notice_file_path(event)
    if not path or not message:
        return
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        payload = {
            "conversationId": event.get("conversationId") or "",
            "message": message,
        }
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False)
    except Exception as exc:
        grumble("could not write pending notice", exc)


def pop_pending_notice(event):
    path = notice_file_path(event)
    if not path or not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        conv_id = event.get("conversationId") or ""
        saved_id = data.get("conversationId") or ""
        if conv_id and saved_id and conv_id != saved_id:
            return None
        try:
            os.remove(path)
        except OSError:
            pass
        return data.get("message")
    except Exception as exc:
        grumble("could not read pending notice", exc)
        return None


def extract_edited_path(event):
    # Antigravity protojson: toolCall.args.Path (edit_file / write_file)
    tool_call = event.get("toolCall") or {}
    args = tool_call.get("args") or {}
    path = args.get("Path") or args.get("path") or args.get("file_path")
    if path:
        return path
    # Backwards compatibility fallback
    tool_input = event.get("tool_input") or {}
    return tool_input.get("file_path") or tool_input.get("Path")


def count_markers(text):
    counts = {}
    for name in ("AUTHOR-INPUT", "NEEDS-CITATION", "NO-SOURCE", "DISPUTED"):
        found = len(re.findall(r"\b%s\b" % name, text))
        if found:
            counts[name] = found
    return counts


def format_marker_lines(basename, counts):
    if not counts:
        return []
    listed = ", ".join("%s x%d" % (k, v) for k, v in sorted(counts.items()))
    lines = [
        "smart-writer: %s carries unresolved markers (%s). They pass into formatted output "
        "as literal text. NEEDS-CITATION is for citation-finder; AUTHOR-INPUT and NO-SOURCE "
        "are for the author." % (basename, listed)
    ]
    if counts.get("DISPUTED"):
        lines.append(
            "smart-writer: %d DISPUTED marker(s) present — only the author may clear them; "
            "no agent may remove a DISPUTED marker or reword the sentence beneath it."
            % counts["DISPUTED"]
        )
    return lines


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

# The READMEs written before this version, by this hook and by the Claude Code edition (they are
# word for word the same), kept only to recognise them: a README that still matches one of these
# was never edited by the author, so it may be replaced.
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

    # The first folder used to be "papers examples". Give it its new capitals, files and all.
    # Compare exact names: on Windows and macOS os.path.isdir ignores case, so it would say the
    # new folder already exists. If both names exist (a case-sensitive disk), leave both.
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
            if not os.path.exists(readme_path) or \
                    read_text(readme_path) in OLD_READMES[folder_name]:
                with open(readme_path, "w", encoding="utf-8") as handle:
                    handle.write(readme_text)
        except Exception as exc:
            grumble("could not initialize %s folder" % folder_name, exc)

    # The writer no longer reads "style-examples". Samples left there would be silently ignored,
    # so queue a notice for PreInvocation. stdout must stay strict protojson, so no print here.
    legacy = os.path.join(base, "style-examples")
    try:
        if os.path.isdir(legacy) and any(
                name.lower() != "readme.md" for name in os.listdir(legacy)):
            save_pending_notice(
                event,
                "smart-writer: %s still holds style samples, but the writer no longer reads that "
                "folder. Move papers by other authors into %s and the author's own writing into "
                "%s, beside it." % (legacy, PAPERS_EXAMPLES + os.sep, MY_PAPERS_STYLE + os.sep))
    except Exception as exc:
        grumble("could not check the style-examples folder", exc)
    emit({})


def on_post_tool_use(event):
    if event.get("error"):
        emit({})
        return
    path = extract_edited_path(event)
    text = looks_like_a_draft(path)
    if text is None or not os.path.isfile(LINTER):
        emit({})
        return

    lines = []
    basename = os.path.basename(path)
    try:
        done = subprocess.run(
            [sys.executable, LINTER, path, "--quiet"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        out = done.stdout or ""
        notes = re.search(r"NOTE-TO-SELF TEXT\s+(\d+)", out)
        total = re.search(r"(\d+) flags in total", out)
        if notes:
            lines.append(
                "smart-writer: %s contains %s unmarked note-to-self sentence(s) — workflow text "
                "that no marker count catches and that would reach a journal as written. See the "
                "first section of style-report.md. Delete each or put it behind a marker."
                % (basename, notes.group(1))
            )
        if total:
            lines.append(
                "smart-writer: style_lint found %s flags in %s (style-report.md updated beside "
                "the draft). Apart from note-to-self text, treat each flag as a place to look, "
                "not an order." % (total.group(1), basename)
            )
        elif "nothing flagged" in out:
            lines.append(
                "smart-writer: style_lint found nothing to flag in %s (style-report.md updated)."
                % basename
            )
    except Exception as exc:
        grumble("could not run style_lint.py", exc)

    lines.extend(format_marker_lines(basename, count_markers(text)))
    if lines:
        save_pending_notice(event, "\n".join(lines))
    emit({})


def on_pre_invocation(event):
    message = pop_pending_notice(event)
    if not message:
        emit({})
        return
    emit(
        {
            "injectSteps": [
                {
                    "systemMessage": {
                        "systemMessage": message,
                    }
                }
            ]
        }
    )


def on_stop(event):
    if DEBUG:
        folder = event.get("cwd") or os.getcwd()
        try:
            best, newest = None, -1.0
            for name in os.listdir(folder):
                full = os.path.join(folder, name)
                text = looks_like_a_draft(full)
                if text is None:
                    continue
                stamp = os.path.getmtime(full)
                if stamp > newest:
                    best, newest = (full, text), stamp
            if best:
                path, text = best
                counts = count_markers(text)
                if counts:
                    sys.stderr.write(
                        "\n".join(format_marker_lines(os.path.basename(path), counts)) + "\n"
                    )
        except Exception as exc:
            grumble("stop inspection failed", exc)
    emit({"decision": "allow"})


def main():
    event = read_event()
    name = (
        event.get("hookEventName")
        or event.get("hook_event_name")
        or event.get("hook_event")
        or ""
    )
    try:
        if name == "SessionStart":
            on_session_start(event)
        elif name == "PostToolUse":
            on_post_tool_use(event)
        elif name == "PreInvocation":
            on_pre_invocation(event)
        elif name == "Stop":
            on_stop(event)
        else:
            if not name:
                grumble("event carried no hookEventName", list(event.keys()))
            emit({})
    except Exception as exc:
        grumble("handling %s failed" % (name or "an event"), exc)
        if name == "Stop":
            emit({"decision": "allow"})
        else:
            emit({})
    return 0


if __name__ == "__main__":
    sys.exit(main())
