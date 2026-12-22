#!/usr/bin/env python3
"""Count the words in a Markdown manuscript, per section, the way a journal counts them.

The `writer` agent has no shell, so it cannot run this: whoever is driving the writer runs it
and reports the numbers back.

What is excluded from a section's count:

  - YAML frontmatter
  - fenced code blocks (``` or ~~~)
  - HTML comments
  - table rows (any line starting with "|"), because journals count tables separately
  - image lines (![alt](path))
  - citation markers: [@Key], [@A; @B]
  - this plugin's markers: NO-SOURCE, NEEDS-CITATION, and AUTHOR-INPUT to the end of its line
  - Markdown punctuation that is not a word: #, *, _, >, -, backticks, link brackets

What is counted: heading text, ordinary prose, numbers and units. A hyphenated or slashed term
("beta-cell", "mg/kg") is one word, as a word processor counts it.

Sections named "Abstract" and "References" and any section whose name mentions figure or table
legends are counted but kept out of the main-text total, since journal limits treat them apart.

Usage:
    python word_count.py <draft.md> [--limit N] [--abstract-limit N] [--section NAME] [--quiet]

Exit codes: 0 within limits (or none given), 1 a limit is exceeded, 2 bad usage or unreadable file.
"""

import argparse
import re
import sys

try:                                        # keep non-ASCII section titles printable on Windows
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                           # pragma: no cover - older Python, or an odd stream
    pass

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")
TABLE_ROW = re.compile(r"^\s*\|")
IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
CITATION = re.compile(r"\[@[^\]]*\]")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
#  Markers that carry a trailing reason are dropped to the end of their line; the bare ones are
#  dropped on their own. Keep both lists in step with the skill's Markers section.
AUTHOR_INPUT = re.compile(r"(?:⚠️?\s*)?(?:AUTHOR-INPUT|DISPUTED).*$", re.M)
# NEEDS-CITATION may carry the source the writer found on the web — ": PMID <id>", ": DOI <id>" or
# ": URL <url>". That suffix is part of the marker, not prose, and is dropped with it.
BARE_MARKER = re.compile(
    r"(?:⚠️?\s*)?\b(?:NO-SOURCE\b|NEEDS-CITATION\b(?:\s*:\s*(?:PMID|DOI|URL):?\s*\S+)?)")
LINK_TEXT = re.compile(r"\[([^\]]*)\]\([^)]*\)")        # keep the text, drop the target
WORD = re.compile(r"[^\W_]", re.UNICODE)                # a token is a word if it has one of these

APART = (
    (re.compile(r"^abstract\b", re.I), "abstract"),
    (re.compile(r"^references?\b", re.I), "references"),
    (re.compile(r"(figure|table)\s+legends?\b", re.I), "legends"),
    (re.compile(r"^legends?\b", re.I), "legends"),
)


def strip_frontmatter(lines):
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() in ("---", "..."):
                return lines[i + 1:]
    return lines


def count_words(text):
    text = HTML_COMMENT.sub(" ", text)
    text = IMAGE.sub(" ", text)
    text = CITATION.sub(" ", text)
    text = AUTHOR_INPUT.sub(" ", text)
    text = BARE_MARKER.sub(" ", text)
    text = LINK_TEXT.sub(r"\1", text)
    text = re.sub(r"[#*_>`~\[\]]", " ", text)
    return sum(1 for token in text.split() if WORD.search(token))


def kind_of(title):
    for pattern, name in APART:
        if pattern.search(title):
            return name
    return "body"


def parse(path):
    """Return [(title, kind, word_count)] plus the marker tally."""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            lines = handle.read().splitlines()
    except OSError as exc:
        sys.stderr.write("error: cannot read %s: %s\n" % (path, exc))
        raise SystemExit(2)

    lines = strip_frontmatter(lines)
    sections = [["(before the first heading)", "body", []]]
    in_fence = False

    for line in lines:
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence or TABLE_ROW.match(line):
            continue
        match = HEADING.match(line)
        if match:
            title = match.group(2).strip() or "(untitled)"
            sections.append([title, kind_of(title), [title]])
        else:
            sections[-1][2].append(line)

    if not sections[0][2]:
        sections.pop(0)

    whole = "\n".join(lines)
    markers = {}
    for name in ("NEEDS-CITATION", "NO-SOURCE", "AUTHOR-INPUT", "DISPUTED"):
        markers[name] = len(re.findall(r"\b%s\b" % name, whole))
    counted = [(t, k, count_words("\n".join(body))) for t, k, body in sections]
    if counted and counted[0][0].startswith("(before") and counted[0][2] == 0:
        counted.pop(0)                      # nothing but blank lines above the first heading
    return counted, markers


def main():
    parser = argparse.ArgumentParser(
        description="Count words per section of a Markdown manuscript.")
    parser.add_argument("draft", help="path to the draft (.md)")
    parser.add_argument("--limit", type=int, help="main-text word limit, for the verdict")
    parser.add_argument("--abstract-limit", type=int, help="abstract word limit")
    parser.add_argument("--section", help="report only sections whose name contains this text")
    parser.add_argument("--quiet", action="store_true", help="totals only, no per-section table")
    args = parser.parse_args()

    sections, markers = parse(args.draft)
    if not sections:
        print("The draft has no countable text.")
        return 0

    shown = sections
    if args.section:
        needle = args.section.lower()
        shown = [s for s in sections if needle in s[0].lower()]
        if not shown:
            sys.stderr.write("error: no section name contains %r\n" % args.section)
            return 2

    width = max(len(title) for title, _, _ in shown)
    if not args.quiet:
        print("Words per section (%s)" % args.draft)
        print()
        for title, kind, count in shown:
            note = "" if kind == "body" else "   [counted apart: %s]" % kind
            print("  %-*s  %6d%s" % (width, title, count, note))
        print()

    body = sum(c for _, k, c in sections if k == "body")
    abstract = sum(c for _, k, c in sections if k == "abstract")
    legends = sum(c for _, k, c in sections if k == "legends")
    references = sum(c for _, k, c in sections if k == "references")

    def total(label, count, note=""):
        print("  %-21s %6d%s" % (label, count, note))

    total("Main text", body, "   (excludes abstract, legends and references)")
    if abstract:
        total("Abstract", abstract)
    if legends:
        total("Figure/table legends", legends)
    if references:
        total("References", references)
    total("Everything", body + abstract + legends + references)

    if any(markers.values()):
        print()
        print("  Markers still in the draft: " + ", ".join(
            "%s x%d" % (name, n) for name, n in sorted(markers.items()) if n))

    over = False
    if args.limit is not None:
        print()
        if body > args.limit:
            print("  OVER the main-text limit by %d words (%d of %d)."
                  % (body - args.limit, body, args.limit))
            over = True
        else:
            print("  Within the main-text limit: %d of %d, %d to spare."
                  % (body, args.limit, args.limit - body))
    if args.abstract_limit is not None and abstract:
        if abstract > args.abstract_limit:
            print("  OVER the abstract limit by %d words (%d of %d)."
                  % (abstract - args.abstract_limit, abstract, args.abstract_limit))
            over = True
        else:
            print("  Abstract within its limit: %d of %d." % (abstract, args.abstract_limit))

    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
