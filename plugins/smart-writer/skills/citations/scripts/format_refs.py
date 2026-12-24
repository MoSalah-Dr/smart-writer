#!/usr/bin/env python3
"""Turn a Markdown draft with [@Key] citations + a BibTeX file into a Word file
formatted in a journal's citation style (via Pandoc --citeproc and a CSL file).

Before calling Pandoc it checks that:
  * every cited key exists in the .bib  (missing keys -> error, exit 1)
  * which .bib entries are never cited   (reported as a warning only)

Usage:
    python format_refs.py DRAFT.md REFERENCES.bib STYLE.csl OUTPUT.docx [--pandoc PATH]

Exit codes: 0 ok, 1 missing citation keys, 2 bad arguments / files, 3 Pandoc failed.
Standard library only; needs Pandoc >= 2.11 (for --citeproc).
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

# Pandoc citation key: starts with a letter, digit or _, may contain internal
# punctuation (: . # $ % & - + ? < > ~ /) as long as it is followed by a word char.
_KEY = r"[\w](?:[\w]|[:.#$%&\-+?<>~/](?=[\w]))*"
# @Key or @{Key}, not preceded by a word char (so e-mail addresses are skipped).
CITE_RE = re.compile(r"(?<![\w@])-?@(?:\{([^{}]+)\}|(" + _KEY + r"))")
# Code that Pandoc would not treat as citations.
FENCED_RE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.MULTILINE | re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
YAML_RE = re.compile(r"\A---\s*\n.*?\n(?:---|\.\.\.)\s*\n", re.DOTALL)
# BibTeX entry header: @type{key,
BIB_ENTRY_RE = re.compile(r"@\s*(\w+)\s*[{(]\s*([^,\s]+)\s*,")
BIB_SKIP_TYPES = {"comment", "string", "preamble"}


def fail(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        fail(f"{path} is not UTF-8 encoded. Save it as UTF-8 and retry.")
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")


def cited_keys(markdown):
    """Return citation keys in order of first appearance."""
    text = YAML_RE.sub("", markdown, count=1)
    text = FENCED_RE.sub("", text)
    text = INLINE_CODE_RE.sub("", text)
    seen = {}
    for m in CITE_RE.finditer(text):
        key = (m.group(1) or m.group(2)).strip()
        seen.setdefault(key, None)
    return list(seen)


def bib_keys(bibtex):
    keys, dupes = [], []
    for m in BIB_ENTRY_RE.finditer(bibtex):
        if m.group(1).lower() in BIB_SKIP_TYPES:
            continue
        key = m.group(2)
        (dupes if key in keys else keys).append(key)
    return keys, dupes


def find_pandoc(explicit):
    if explicit:
        if Path(explicit).is_file():
            return explicit
        fail(f"Pandoc not found at {explicit}")
    found = shutil.which("pandoc")
    if found:
        return found
    # Default per-user location of the Windows installer.
    for base in (os.environ.get("LOCALAPPDATA"), os.environ.get("ProgramFiles")):
        if base:
            candidate = Path(base) / "Pandoc" / "pandoc.exe"
            if candidate.is_file():
                return str(candidate)
    fail("Pandoc not found. Install it (https://pandoc.org/installing.html) "
         "or pass --pandoc C:\\path\\to\\pandoc.exe")


def print_list(title, items):
    print(f"{title} ({len(items)}):")
    for item in items:
        print(f"  - {item}")
    if not items:
        print("  (none)")


def main():
    if hasattr(sys.stdout, "reconfigure"):  # Windows consoles may not be UTF-8
        sys.stdout.reconfigure(errors="replace", line_buffering=True)
        sys.stderr.reconfigure(errors="replace")

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("draft", help="Markdown draft with [@Key] citations")
    ap.add_argument("bib", help="BibTeX file (references.bib)")
    ap.add_argument("csl", help="CSL style file, e.g. vancouver.csl")
    ap.add_argument("output", help="output Word file (.docx)")
    ap.add_argument("--pandoc", help="path to pandoc executable (default: search PATH)")
    args = ap.parse_args()

    for label, path in (("draft", args.draft), ("bib", args.bib), ("csl", args.csl)):
        if not Path(path).is_file():
            fail(f"{label} file not found: {path}")
    out = Path(args.output)
    if out.suffix.lower() != ".docx":
        fail(f"output must end in .docx: {out}")
    if not out.parent.exists():
        fail(f"output folder does not exist: {out.parent}")

    cited = cited_keys(read_text(args.draft))
    in_bib, dupes = bib_keys(read_text(args.bib))
    bib_set = set(in_bib)
    missing = [k for k in cited if k not in bib_set]
    unused = [k for k in in_bib if k not in set(cited)]

    print(f"Draft: {args.draft}  ->  {len(cited)} distinct citation key(s)")
    print(f"Bib:   {args.bib}  ->  {len(in_bib)} entr{'y' if len(in_bib) == 1 else 'ies'}")
    print()
    print_list("Cited in draft but MISSING from .bib", missing)
    print()
    print_list("In .bib but NEVER cited (warning only)", unused)
    if dupes:
        print()
        print_list("DUPLICATE keys in .bib (Pandoc uses one of them)", sorted(set(dupes)))
    print()

    if missing:
        lower = {k.lower(): k for k in in_bib}
        for k in missing:
            if k.lower() in lower:
                print(f"  hint: '{k}' differs only in case from .bib key '{lower[k.lower()]}' "
                      "(keys are case-sensitive)", file=sys.stderr)
        fail(f"{len(missing)} citation key(s) not found in {args.bib}. "
             "Add them to the .bib or fix the [@Key] markers. No output written.", code=1)

    cmd = [find_pandoc(args.pandoc), args.draft,
           "--from", "markdown", "--to", "docx",
           "--lua-filter", str(Path(__file__).with_name("sentence_citations.lua")),
           "--citeproc", "--bibliography", args.bib, "--csl", args.csl,
           "--lua-filter", str(Path(__file__).with_name("bold_citations.lua")),
           "--output", str(out)]
    print("Running: " + subprocess.list2cmdline(cmd))
    result = subprocess.run(cmd, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    if result.stdout.strip():
        print(result.stdout.strip())
    if result.stderr.strip():
        print(result.stderr.strip(), file=sys.stderr)
    if result.returncode != 0:
        fail(f"Pandoc exited with code {result.returncode}.", code=3)
    print(f"OK: wrote {out}")


if __name__ == "__main__":
    main()
