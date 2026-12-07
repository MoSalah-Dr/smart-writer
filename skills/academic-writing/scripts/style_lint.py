#!/usr/bin/env python3
"""Flag the mechanical tells of machine-written prose in a Markdown manuscript.

Four checks:

  1. **Phrases** — every phrase in the "Inflation" and "Filler" tables of
     references/ai-phrases.md, with the plain alternative that file gives. The list is read from
     that file at run time, so editing the reference file changes the lint. The "Legitimate uses"
     section is deliberately not read: those words are correct in a paper.
  2. **Sentence-length variation** — a paragraph whose sentences are all about the same length
     reads as generated even when every sentence is true.
  3. **Repeated openers** — the same first word starting several sentences in a section, or two in
     a row.
  4. **Transition density** — how often a sentence opens with however/moreover/furthermore and the
     rest, plus any sentence that stacks two of them.

Three-item lists are counted and reported without being flagged: in a Methods section most of them
are real lists.

Nothing here is an error. Every flag is a place for a human to look, and the thresholds are printed
in the report so the numbers can be argued with.

The `writer` agent has no shell and cannot run this. The orchestrator runs it after each section,
and the reviewer reads the report later.

Usage:
    python style_lint.py <draft.md> [--ai-phrases PATH] [--out PATH] [--section NAME] [--quiet]

Exit codes: 0 nothing flagged, 1 something flagged, 2 bad usage or unreadable file.
"""

import argparse
import datetime
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                           # pragma: no cover - older Python, or an odd stream
    pass

# --- thresholds, all arguable ------------------------------------------------------------------
MIN_SENTENCES = 3          # a paragraph needs this many before its rhythm is judged
MONOTONE_SD = 4.0          # sentence-length SD below this is monotonous
LONG_MEAN = 30.0           # mean sentence length above this is heavy
LONG_SENTENCE = 45         # a single sentence this long should probably be split
OPENER_REPEATS = 3         # same opening word this many times in a section
TRANSITION_RATIO = 0.35    # share of sentences opening with a transition word
TRIPLET_NOTE = 4           # three-item lists per section before the report mentions it

TRANSITIONS = {
    "however", "moreover", "furthermore", "additionally", "therefore", "thus", "hence",
    "consequently", "nevertheless", "nonetheless", "notably", "importantly", "interestingly",
    "remarkably", "surprisingly", "similarly", "likewise", "conversely", "indeed", "overall",
    "subsequently", "accordingly", "finally", "firstly", "secondly", "thirdly", "also",
}

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")
TABLE_ROW = re.compile(r"^\s*\|")
IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
CITATION = re.compile(r"\[@[^\]]*\]")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
MARKER_LINE = re.compile(
    r"^\s*(?:\u26a0\ufe0f?\s*)?(?:AUTHOR-INPUT|NEEDS-CITATION|NO-SOURCE|DISPUTED)\b")
BARE_MARKER = re.compile(r"(?:\u26a0\ufe0f?\s*)?\b(?:NO-SOURCE|NEEDS-CITATION)\b")
LINK_TEXT = re.compile(r"\[([^\]]*)\]\([^)]*\)")
WORD = re.compile(r"[^\W_]", re.UNICODE)
TRIPLET = re.compile(r"\b[\w-]+(?:\s+[\w-]+){0,2},\s+[\w-]+(?:\s+[\w-]+){0,2},?\s+and\s+[\w-]+")

# Sentences that read as a note to self or as workflow talk rather than as manuscript prose.
# A marked sentence can never reach this check: marker lines are stripped before any check runs,
# so these fire only on text that carries no marker at all — which is the whole point. Unmarked
# provisional prose is invisible to every marker count and ships to the journal as written.
#
# These deliberately do NOT include legitimate scientific uncertainty. "It is unclear whether",
# "remains unknown" and "has not been established" are proper hedging in a Discussion and are not
# listed. What is listed is talk about the authors' own process.
ADMIN = [
    (re.compile(r"\bnot yet (?:settled|decided|confirmed|available|supplied|written)\b", re.I),
     "says a decision or a fact is still outstanding"),
    (re.compile(r"\b(?:to be|still to be) "
                r"(?:confirmed|decided|added|inserted|completed|supplied|filled in)\b", re.I),
     "promises something will be added later"),
    (re.compile(r"\b(?:TBC|TBD|TODO|FIXME|XXX)\b"), "a work-note token"),
    (re.compile(r"\bplaceholder\b", re.I), "calls itself a placeholder"),
    (re.compile(r"\bneeds? to be (?:looked up|checked|confirmed|found out)\b", re.I),
     "says someone still has to look it up"),
    (re.compile(r"\b(?:ask|check with|confirm with|chase)\s+(?:the\s+)?"
                r"(?:author|statistician|supervisor|co-?author)\b", re.I),
     "an instruction to ask someone"),
    (re.compile(r"\bwhich of the (?:two|three) applies\b", re.I),
     "leaves a choice to the reader"),
    (re.compile(r"\bonce (?:the )?(?:author|statistician|supervisor) "
                r"(?:answers|confirms|decides|returns|replies)\b", re.I),
     "waits on a named person"),
    (re.compile(r"\b(?:awaiting|pending) (?:the )?"
                r"(?:answer|confirmation|result|decision|data|number)\b", re.I),
     "says it is waiting on something"),
    (re.compile(r"\[\s*(?:\?|TBD|TBC|insert|add|fill|check)[^\]]*\]", re.I),
     "an editorial bracket"),
    (re.compile(r"\?\?\?|\(\s*\?\s*\)"), "a bare question mark left in the text"),
    (re.compile(r"\bsee (?:my|the) note\b", re.I), "points at a note that is not in the paper"),
    (re.compile(r"\bI (?:do not|don't|can ?not|can't) remember\b", re.I),
     "a note about the authors' own recall"),
]

ABBREV = re.compile(
    r"\b(?:i\.p|i\.v|s\.c|p\.o|e\.g|i\.e|cf|vs|et\sal|approx|ca|Fig|Figs|Eq|No|Dr|Prof|Inc|Ltd)\.",
    re.I)


# --- reading the phrase list -------------------------------------------------------------------

def load_phrases(path):
    """Pull (phrase, replacement) out of the Inflation and Filler tables of ai-phrases.md."""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            lines = handle.read().splitlines()
    except OSError as exc:
        sys.stderr.write("error: cannot read the phrase list %s: %s\n" % (path, exc))
        raise SystemExit(2)

    wanted = ("inflation", "filler")
    section = None
    pairs = []
    for line in lines:
        match = HEADING.match(line)
        if match:
            section = match.group(2).strip().lower()
            continue
        if section not in wanted or not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or set(cells[0]) <= set("-: "):
            continue
        if cells[0].lower() in ("instead of", "phrase"):
            continue
        replacement = re.sub(r"[`*]", "", cells[1]).strip()
        for raw in cells[0].split(","):
            phrase = re.sub(r"\([^)]*\)", "", raw)            # drop "(of a finding)"
            phrase = re.sub(r"[`*…]", "", phrase).strip(" .")
            if len(phrase) >= 3:
                pairs.append((phrase, replacement))
    if not pairs:
        sys.stderr.write("error: no phrases found in %s\n" % path)
        raise SystemExit(2)
    return pairs


# --- reading the draft -------------------------------------------------------------------------

def clean(text):
    text = HTML_COMMENT.sub(" ", text)
    text = IMAGE.sub(" ", text)
    text = CITATION.sub(" ", text)
    text = BARE_MARKER.sub(" ", text)
    text = LINK_TEXT.sub(r"\1", text)
    return re.sub(r"[*_`]", "", text)


def read_sections(path):
    """[(title, [paragraph, ...])] with headings, tables, code and marker lines removed."""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            lines = handle.read().splitlines()
    except OSError as exc:
        sys.stderr.write("error: cannot read %s: %s\n" % (path, exc))
        raise SystemExit(2)

    if lines and lines[0].strip() == "---":                   # YAML frontmatter
        for i in range(1, len(lines)):
            if lines[i].strip() in ("---", "..."):
                lines = lines[i + 1:]
                break

    sections = [("(before the first heading)", [])]
    in_fence = False
    for line in lines:
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence or TABLE_ROW.match(line) or MARKER_LINE.match(line):
            continue
        match = HEADING.match(line)
        if match:
            sections.append((match.group(2).strip() or "(untitled)", []))
        else:
            sections[-1][1].append(line)

    out = []
    for title, body in sections:
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", "\n".join(body)) if p.strip()]
        paragraphs = [clean(p.replace("\n", " ")) for p in paragraphs]
        paragraphs = [p for p in paragraphs if WORD.search(p)]
        if paragraphs:
            out.append((title, paragraphs))
    return out


def sentences(paragraph):
    protected = re.sub(r"(\d)\.(\d)", "\\1\x00\\2", paragraph)
    protected = ABBREV.sub(lambda m: m.group(0).replace(".", "\x00"), protected)
    protected = re.sub(r"\b([A-Z])\.", "\\1\x00", protected)
    parts = re.split(r"(?<=[.!?])\s+", protected)
    return [p.replace("\x00", ".").strip() for p in parts if WORD.search(p)]


def words(text):
    return [t for t in text.split() if WORD.search(t)]


def stdev(values):
    if len(values) < 2:
        return 0.0
    mean = sum(values) / float(len(values))
    return (sum((v - mean) ** 2 for v in values) / float(len(values))) ** 0.5


# --- the checks --------------------------------------------------------------------------------

def check(sections, pairs):
    phrase_hits, rhythm, openers, transitions, triplets, admin = [], [], [], [], [], []

    compiled = [(p, r, re.compile(r"(?<!\w)" + re.escape(p).replace(r"\ ", r"\s+") + r"(?!\w)",
                                 re.I)) for p, r in pairs]

    for title, paragraphs in sections:
        all_sentences, opening = [], {}
        for index, paragraph in enumerate(paragraphs, 1):
            sents = sentences(paragraph)
            all_sentences.extend(sents)
            lengths = [len(words(s)) for s in sents]

            for phrase, replacement, pattern in compiled:
                for found in pattern.finditer(paragraph):
                    phrase_hits.append((title, index, found.group(0), replacement))

            for sent in sents:
                for pattern, why in ADMIN:
                    if pattern.search(sent):
                        short = sent if len(sent) <= 120 else sent[:117] + "..."
                        admin.append((title, index, short, why))
                        break            # one flag per sentence is enough to go and look

            count = len(TRIPLET.findall(paragraph))
            if count:
                triplets.append((title, index, count))

            if len(sents) >= MIN_SENTENCES:
                spread, mean = stdev(lengths), sum(lengths) / float(len(lengths))
                notes = []
                if spread < MONOTONE_SD:
                    notes.append("all much the same length")
                if mean > LONG_MEAN:
                    notes.append("heavy on average")
                longest = max(lengths)
                if longest > LONG_SENTENCE:
                    notes.append("longest is %d words" % longest)
                if notes:
                    rhythm.append((title, index, len(sents), mean, spread, "; ".join(notes)))

            previous = None
            for sent in sents:
                first = words(sent)[0].strip(",;:").lower() if words(sent) else ""
                if first:
                    opening[first] = opening.get(first, 0) + 1
                    if first == previous:
                        openers.append((title, "two in a row open with \u201c%s\u201d" % first))
                    previous = first

        for word, n in sorted(opening.items()):
            if n >= OPENER_REPEATS:
                openers.append((title, "\u201c%s\u201d opens %d sentences" % (word, n)))

        if all_sentences:
            opens = 0
            for sent in all_sentences:
                tokens = [w.strip(",;:").lower() for w in words(sent)[:2]]
                if tokens and tokens[0] in TRANSITIONS:
                    opens += 1
                    if len(tokens) > 1 and tokens[1] in TRANSITIONS:
                        transitions.append((title, "stacked: \u201c%s %s\u201d"
                                            % (tokens[0], tokens[1])))
            ratio = opens / float(len(all_sentences))
            if ratio > TRANSITION_RATIO:
                transitions.append((title, "%d of %d sentences open with a transition (%.0f%%)"
                                    % (opens, len(all_sentences), ratio * 100)))

    return phrase_hits, rhythm, openers, transitions, triplets, admin


# --- the report --------------------------------------------------------------------------------

def write_report(path, draft, sections, results, phrase_count):
    phrase_hits, rhythm, openers, transitions, triplets, admin = results
    flags = len(phrase_hits) + len(rhythm) + len(openers) + len(transitions) + len(admin)
    out = []
    add = out.append

    add("# Style report")
    add("")
    add("- Draft: %s  \u00b7  Checked: %s" % (os.path.basename(draft),
                                              datetime.date.today().isoformat()))
    add("- Sections read: %d  \u00b7  Phrases in the list: %d" % (len(sections), phrase_count))
    add("- Flags: %d  (%d note-to-self, %d phrase, %d rhythm, %d opener, %d transition)"
        % (flags, len(admin), len(phrase_hits), len(rhythm), len(openers), len(transitions)))
    add("")
    add("Everything below the first section is a place to look, not an error, and the thresholds "
        "are at the end so you can disagree with them. **The first section is different:** "
        "unmarked administrative text is a submission defect, because no marker count catches it.")
    add("")

    add("## Notes to self and administrative text")
    add("")
    if admin:
        add("Sentences that read as workflow talk rather than as manuscript prose, and that carry "
            "**no marker** \u2014 so nothing else in this pipeline would catch them and they would "
            "reach a journal as written. Either delete each one or put it behind a marker.")
        add("")
        add("| Section | Para | Sentence | Why it was flagged |")
        add("|---|---|---|---|")
        for title, index, sent, why in admin:
            add("| %s | %d | %s | %s |" % (title, index, sent.replace("|", "\\|"), why))
    else:
        add("None. Nothing in the draft reads as a note to self.")
    add("")

    add("## Phrases to replace")
    add("")
    if phrase_hits:
        add("| Section | Para | Found | Instead |")
        add("|---|---|---|---|")
        for title, index, found, replacement in phrase_hits:
            add("| %s | %d | %s | %s | " % (title, index, found, replacement))
    else:
        add("None.")
    add("")

    add("## Sentence-length variation")
    add("")
    if rhythm:
        add("| Section | Para | Sentences | Mean | SD | Note |")
        add("|---|---|---|---|---|---|")
        for title, index, n, mean, spread, note in rhythm:
            add("| %s | %d | %d | %.1f | %.1f | %s |" % (title, index, n, mean, spread, note))
    else:
        add("Nothing flagged.")
    add("")

    add("## Repeated openers")
    add("")
    if openers:
        for title, note in openers:
            add("- **%s** — %s" % (title, note))
    else:
        add("Nothing flagged.")
    add("")

    add("## Transition words")
    add("")
    if transitions:
        for title, note in transitions:
            add("- **%s** — %s" % (title, note))
    else:
        add("Nothing flagged.")
    add("")

    add("## Three-item lists (counted, not flagged)")
    add("")
    if triplets:
        per_section = {}
        for title, _, count in triplets:
            per_section[title] = per_section.get(title, 0) + count
        for title, count in sorted(per_section.items()):
            tail = "  \u2014 worth a look" if count >= TRIPLET_NOTE else ""
            add("- %s: %d%s" % (title, count, tail))
        add("")
        add("In a Methods section most of these are real lists. The habit to watch for is a third "
            "item added because three sounds complete.")
    else:
        add("None found.")
    add("")

    add("## Thresholds used")
    add("")
    add("| Check | Threshold |")
    add("|---|---|")
    add("| Paragraph judged for rhythm | at least %d sentences |" % MIN_SENTENCES)
    add("| Monotonous | sentence-length SD below %.1f |" % MONOTONE_SD)
    add("| Heavy | mean sentence above %.0f words |" % LONG_MEAN)
    add("| Over-long sentence | above %d words |" % LONG_SENTENCE)
    add("| Repeated opener | same word opens %d sentences in a section |" % OPENER_REPEATS)
    add("| Consecutive openers | two sentences in a row open with the same word |")
    add("| Transition density | above %.0f%% of sentences |" % (TRANSITION_RATIO * 100))
    add("")

    try:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(out) + "\n")
    except OSError as exc:
        sys.stderr.write("error: cannot write %s: %s\n" % (path, exc))
        raise SystemExit(2)
    return flags


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    parser = argparse.ArgumentParser(description="Flag the mechanical tells of generated prose.")
    parser.add_argument("draft", help="path to the draft (.md)")
    parser.add_argument("--ai-phrases",
                        default=os.path.join(here, "..", "references", "ai-phrases.md"),
                        help="the phrase list (default: the skill's own ai-phrases.md)")
    parser.add_argument("--out", help="report path (default: style-report.md beside the draft)")
    parser.add_argument("--section", help="only sections whose name contains this text")
    parser.add_argument("--quiet", action="store_true", help="write the report, print only totals")
    args = parser.parse_args()

    pairs = load_phrases(args.ai_phrases)
    sections = read_sections(args.draft)
    if args.section:
        needle = args.section.lower()
        sections = [s for s in sections if needle in s[0].lower()]
        if not sections:
            sys.stderr.write("error: no section name contains %r\n" % args.section)
            return 2

    results = check(sections, pairs)
    out = args.out or os.path.join(os.path.dirname(os.path.abspath(args.draft)),
                                   "style-report.md")
    flags = write_report(out, args.draft, sections, results, len(pairs))

    phrase_hits, rhythm, openers, transitions, _, admin = results
    print("Style report: %s" % out)
    if admin:
        print("  NOTE-TO-SELF TEXT  %4d   unmarked, would ship as written" % len(admin))
    if not args.quiet:
        print("  sections read      %4d" % len(sections))
        print("  phrases in list    %4d" % len(pairs))
        print("  phrase flags       %4d" % len(phrase_hits))
        print("  rhythm flags       %4d" % len(rhythm))
        print("  opener flags       %4d" % len(openers))
        print("  transition flags   %4d" % len(transitions))
    print("  %s" % ("nothing flagged" if not flags else "%d flags in total" % flags))
    return 1 if flags else 0


if __name__ == "__main__":
    sys.exit(main())
