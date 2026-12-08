#!/usr/bin/env python3
"""Flag the mechanical tells of machine-written prose in a Markdown manuscript.

Five checks, and one advisory note:

  1. **Phrases** — every phrase in the "Inflation" and "Filler" tables of
     references/ai-phrases.md, with the plain alternative that file gives. The list is read from
     that file at run time, so editing the reference file changes the lint. The "Legitimate uses"
     section is deliberately not read: those words are correct in a paper.
  2. **Sentence-length variation** — a paragraph whose sentences are all about the same length
     reads as generated even when every sentence is true.
  3. **Repeated openers** — the same first word starting several sentences in a section, or two in
     a row; and the same paragraph frame ("We next asked whether", "Next, we examined whether")
     opening two or more paragraphs of one section.
  4. **Transition density** — how often a sentence opens with however/moreover/furthermore and the
     rest, plus any sentence that stacks two of them.
  5. **Paragraphs that close by restating their opening** — a last sentence that repeats the
     paragraph's first sentence adds length and dilutes the point.
  6. **Long paragraphs with no short sentence** — ADVISORY ONLY. Reported in its own section, never
     counted as a flag, never part of the exit code and never mentioned by the hook. Sentence
     length follows the content; a short sentence added to quiet this note is a tic, and an easy
     place for a claim larger than the data to get in. Nobody is required to make it go away.

Check 5 is the narrative half of the same job: in the Results a paragraph sets up what it will
answer and answers it in its last sentence, and a last sentence that repeats the first is a paragraph ending
on nothing. It is flagged in every section, because a closing restatement is redundant anywhere.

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
FRAME_REPEATS = 2          # paragraphs in one section opening with the "we next asked" frame
TRANSITION_RATIO = 0.35    # share of sentences opening with a transition word
TRIPLET_NOTE = 4           # three-item lists per section before the report mentions it
RESTATE_OVERLAP = 0.5      # share of content words a last sentence may repeat from the first
RESTATE_SHARED = 3         # and this many words at least, before it counts as a restatement
LANDING_SENTENCES = 5      # a paragraph this long should contain one short sentence
SHORT_SENTENCE = 16        # a sentence below this length counts as short

# A paragraph frame that turns a Results section into a formula. One use is fine; the flag is for
# the same frame opening paragraph after paragraph.
FRAME = re.compile(
    r"^(?:we\s+(?:next|then|further|subsequently|also)|next,?\s+we)\s+"
    r"(?:asked|examined|investigated|tested|sought\s+to\s+\w+|assessed|determined|explored|"
    r"evaluated|wanted\s+to\s+\w+|wished\s+to\s+\w+)\s+(?:whether|if|how)\b", re.I)

STOPWORDS = set("""
about above after again against all also and any are because been before being below between both
but can could did does doing down during each few first for from further had has have having here
how into its itself just least less many may might more most much must neither nor not now off
once only other our out over own same second shall she should since some such than that the their
them then there these they third this those three through thus too toward two under until very was
were what when where which while who whom whose will with within without would you your
""".split())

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
# AUTHOR-INPUT and DISPUTED carry a note that runs to the end of the line, the same convention
# word_count.py uses. Left in, the note is read as a sentence: it becomes a paragraph's "last
# sentence" in story_skeleton.py and in the restating-close check.
INLINE_MARKER = re.compile(r"(?:\u26a0\ufe0f?\s*)?\b(?:AUTHOR-INPUT|DISPUTED)\b.*$")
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
    # "to be confirmed" alone is a work note; "to be confirmed in a larger cohort" is hedging,
    # so "confirmed" followed by a study context is not flagged.
    (re.compile(r"\b(?:to be|still to be) "
                r"(?:confirmed(?!\s+(?:in|by(?!\s+(?:the\s+)?(?:authors?|statistician|supervisor|co-?authors?|lab|team|PI)\b)|with|using|across|through|before|after|experimentally|independently|prospectively|clinically)\b)|decided|added|inserted|completed|supplied|filled in)\b",
                re.I),
     "promises something will be added later"),
    (re.compile(r"\b(?:TBC|TBD|TODO|FIXME|XXX)\b"), "a work-note token"),
    (re.compile(r"\bplaceholder\b", re.I), "calls itself a placeholder"),
    (re.compile(r"\bneeds? to be (?:looked up|checked|confirmed(?!\s+(?:in|by(?!\s+(?:the\s+)?(?:authors?|statistician|supervisor|co-?authors?|lab|team|PI)\b)|with|using|across|through|before|after|experimentally|independently|prospectively|clinically)\b)|found out)\b",
                re.I),
     "says someone still has to look it up"),
    (re.compile(r"\b(?:ask|check with|confirm with|chase)\s+(?:the\s+)?"
                r"(?:author|statistician|supervisor|co-?authors?|lab|team|PI|colleagues?)\b", re.I),
     "an instruction to ask someone"),
    # A sentence that opens with an instruction is addressed to a person, not to a reader. The
    # trailing \s keeps "Check-point" and "Checkpoint" out, and the past tense ("We checked",
    # "Asked about") is never matched.
    (re.compile(r"^(?:please\s+)?(?:check|ask|confirm|verify|double-check|find\s+out|remind|chase|"
                r"send|email|look\s+up)\s", re.I),
     "opens with an instruction to someone"),
    (re.compile(r"\bbefore (?:we|I) (?:submit|send|resubmit|finali[sz]e)\b", re.I),
     "refers to the authors' own submission"),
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
            sections[-1][1].append(INLINE_MARKER.sub("", line))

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


def content_words(text):
    """The words in a sentence worth comparing: no stopwords, nothing shorter than four letters."""
    found = set()
    for token in words(text):
        low = token.strip(".,;:!?()[]\"'").lower()
        if len(low) >= 4 and low.isalpha() and low not in STOPWORDS:
            found.add(low)
    return found


def stdev(values):
    if len(values) < 2:
        return 0.0
    mean = sum(values) / float(len(values))
    return (sum((v - mean) ** 2 for v in values) / float(len(values))) ** 0.5


# --- the checks --------------------------------------------------------------------------------

def check(sections, pairs):
    phrase_hits, rhythm, openers, transitions, triplets, admin, story = [], [], [], [], [], [], []
    advisory = []      # reported, never counted: see the module docstring, check 6

    compiled = [(p, r, re.compile(r"(?<!\w)" + re.escape(p).replace(r"\ ", r"\s+") + r"(?!\w)",
                                 re.I)) for p, r in pairs]

    for title, paragraphs in sections:
        all_sentences, opening, framed = [], {}, []
        for index, paragraph in enumerate(paragraphs, 1):
            sents = sentences(paragraph)
            all_sentences.extend(sents)
            if sents and FRAME.search(sents[0]):
                framed.append(index)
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

                opening_words = content_words(sents[0])
                closing_words = content_words(sents[-1])
                shared = opening_words & closing_words
                smaller = min(len(opening_words), len(closing_words))
                if smaller and len(shared) >= RESTATE_SHARED \
                        and len(shared) / float(smaller) >= RESTATE_OVERLAP:
                    story.append((title, index,
                                  "closes by restating its opening (%d of %d words repeat)"
                                  % (len(shared), smaller)))

            if len(sents) >= LANDING_SENTENCES and min(lengths) >= SHORT_SENTENCE:
                advisory.append((title, index,
                              "no short sentence: the shortest of %d is %d words"
                              % (len(sents), min(lengths))))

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

        if len(framed) >= FRAME_REPEATS:
            openers.append((title, "paragraphs %s all open with the \u201cwe next asked whether\u201d "
                                   "frame: a formula; set each one up in its own words"
                            % ", ".join(str(i) for i in framed)))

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

    return phrase_hits, rhythm, openers, transitions, triplets, admin, story, advisory


# --- the report --------------------------------------------------------------------------------

def write_report(path, draft, sections, results, phrase_count):
    phrase_hits, rhythm, openers, transitions, triplets, admin, story, advisory = results
    flags = (len(phrase_hits) + len(rhythm) + len(openers) + len(transitions) + len(admin)
             + len(story))
    out = []
    add = out.append

    add("# Style report")
    add("")
    add("- Draft: %s  \u00b7  Checked: %s" % (os.path.basename(draft),
                                              datetime.date.today().isoformat()))
    add("- Sections read: %d  \u00b7  Phrases in the list: %d" % (len(sections), phrase_count))
    add("- Flags: %d  (%d note-to-self, %d phrase, %d rhythm, %d opener, %d transition, "
        "%d narrative)"
        % (flags, len(admin), len(phrase_hits), len(rhythm), len(openers), len(transitions),
           len(story)))
    if advisory:
        add("- Advisory notes, not counted as flags: %d" % len(advisory))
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

    add("## Narrative rhythm")
    add("")
    if story:
        add("| Section | Para | What was flagged |")
        add("|---|---|---|")
        for title, index, note in story:
            add("| %s | %d | %s |" % (title, index, note))
        add("")
        add("A closing sentence that repeats the opening is a paragraph ending on nothing. In the "
            "Results, end on the answer; in the Discussion, which leads with its claim, end on what "
            "the claim means or how it sits with prior work. Fix the paragraph, not the wording.")
    else:
        add("Nothing flagged.")
    add("")

    add("### Advisory, not counted: long paragraphs with no short sentence")
    add("")
    if advisory:
        add("| Section | Para | Note |")
        add("|---|---|---|")
        for title, index, note in advisory:
            add("| %s | %d | %s |" % (title, index, note))
        add("")
        add("Advice only, and never a task. A short sentence is right where a point deserves to "
            "land; one added to make this note go away is a tic, and an easy place for a claim "
            "larger than the data. If each sentence is long because it carries a qualifier the "
            "data need, leave it.")
    else:
        add("None.")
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
    add("| Formula opener | %d or more paragraphs in a section open with “we next asked "
        "whether” or a close variant |" % FRAME_REPEATS)
    add("| Restating close | last sentence repeats at least %d content words of the first, and "
        "%.0f%% of the shorter one |" % (RESTATE_SHARED, RESTATE_OVERLAP * 100))
    add("| No short sentence (advisory, never counted) | paragraph of %d or more sentences, "
        "shortest is %d words or more |"
        % (LANDING_SENTENCES, SHORT_SENTENCE))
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

    phrase_hits, rhythm, openers, transitions, _, admin, story, advisory = results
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
        print("  narrative flags    %4d" % len(story))
        print("  advisory notes     %4d   not counted" % len(advisory))
    print("  %s" % ("nothing flagged" if not flags else "%d flags in total" % flags))
    return 1 if flags else 0


if __name__ == "__main__":
    sys.exit(main())
