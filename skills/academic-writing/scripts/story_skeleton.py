#!/usr/bin/env python3
"""Print the skeleton of a draft: how each paragraph opens, and how it closes.

This is the mechanical half of the two story tests in references/narrative-craft.md:

  * Read the first sentence of every paragraph in a section, in order. If that sequence does not
    carry the section's argument, the paragraphs are not doing their job.
  * Read the last sentence of every paragraph in the Results, in order. Those sentences are the
    argument. If one of them restates its own paragraph, the paragraph ends on nothing.

Nothing here is a judgement. It is the draft with the middle of every paragraph removed, which is
the view an editor takes and the view a writer cannot see while reading their own prose.

Usage:
    python story_skeleton.py <draft.md> [--section NAME] [--out PATH]

The draft is read with the same section and sentence rules as style_lint.py, so markers, tables,
code fences and the reference list do not appear. --out writes the skeleton beside the draft as
story-skeleton.md; without it the skeleton is printed.
"""

import argparse
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                           # pragma: no cover - older Python, or an odd stream
    pass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from style_lint import read_sections, sentences, words   # noqa: E402


def skeleton(sections):
    out = []
    add = out.append
    add("# Story skeleton")
    add("")
    add("The first and last sentence of every paragraph, with the middle removed. Read the first "
        "column as the section's argument, and the last column as what the reader is left holding.")
    for title, paragraphs in sections:
        add("")
        add("## %s" % title)
        add("")
        add("| Para | Opens with | Closes with |")
        add("|---|---|---|")
        firsts, lasts = [], []
        for index, paragraph in enumerate(paragraphs, 1):
            sents = sentences(paragraph)
            if not sents:
                continue
            firsts.append(sents[0])
            lasts.append(sents[-1])
            add("| %d | %s | %s |" % (index, sents[0].replace("|", "\\|"),
                                      sents[-1].replace("|", "\\|")))
        if firsts:
            add("")
            add("**First sentences, in order**")
            add("")
            for index, sent in enumerate(firsts, 1):
                add("%d. %s" % (index, sent))
            add("")
            add("**Last sentences, in order**")
            add("")
            for index, sent in enumerate(lasts, 1):
                add("%d. %s" % (index, sent))
    return "\n".join(out) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Print the first and last sentence of every "
                                                 "paragraph.")
    parser.add_argument("draft", help="path to the draft (.md)")
    parser.add_argument("--section", help="only sections whose name contains this text")
    parser.add_argument("--out", help="write here instead of printing (default: print)")
    args = parser.parse_args()

    sections = read_sections(args.draft)
    if args.section:
        needle = args.section.lower()
        sections = [s for s in sections if needle in s[0].lower()]
        if not sections:
            sys.stderr.write("error: no section name contains %r\n" % args.section)
            return 2
    if not sections:
        sys.stderr.write("error: no prose found in %s\n" % args.draft)
        return 2

    text = skeleton(sections)
    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8") as handle:
                handle.write(text)
        except OSError as exc:
            sys.stderr.write("error: cannot write %s: %s\n" % (args.out, exc))
            return 2
        paragraphs = sum(len(p) for _, p in sections)
        print("Story skeleton: %s  (%d sections, %d paragraphs)"
              % (args.out, len(sections), paragraphs))
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
