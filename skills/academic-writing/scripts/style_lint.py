#!/usr/bin/env python3
"""Flag the mechanical tells of machine-written prose in a Markdown manuscript.

Checks, and one advisory note:

  1. **Phrases** — every phrase in the "Inflation" and "Filler" tables of
     references/ai-phrases.md, with the plain alternative that file gives. The list is read from
     that file at run time, so editing the reference file changes the lint. The "Legitimate uses"
     section is deliberately not read: those words are correct in a paper.
  2. **Spoken words** — the built-in SPOKEN table below: conversational words and their short
     academic replacements. It lives in the script rather than in the reference file because each
     entry is a decision about register rather than a banned word. A short CLAIM table sits beside
     it for the phrases whose academic replacement would strengthen the claim rather than change
     the register: those are reported with what the swap would assert, and are not offered as a
     swap.
  3. **Characters that are not what they look like** — hidden characters (zero-width, bidi,
     variation selectors, tags) that carry a watermark and change nothing a reader sees; odd spaces
     (thin, hair, ideographic); and Cyrillic or fullwidth letters that pass for Latin ones. Hidden
     characters are the only thing `--fix` rewrites. Odd spaces and look-alike letters are reported
     for a human, because a thin space in "5 mg" can be deliberate and a Cyrillic letter can be the
     author's own keyboard. Marker lines and marker tokens are never examined or rewritten: the
     warning sign on a marker carries a variation selector, which is ordinary text.
  4. **Absolute claims without a hedge** — "the only study", "the largest trial", "never",
     "no evidence" read as claims about every study ever run. A hedge ("to our knowledge", "we
     found") makes the claim the paper can actually support.
  5. **Sentence-length variation** — a paragraph whose sentences are all about the same length
     reads as generated even when every sentence is true.
  6. **Repeated openers** — the same first word starting several sentences in a section, or two in
     a row; and the same paragraph frame ("We next asked whether", "Next, we examined whether")
     opening two or more paragraphs of one section.
  7. **Transition density** — how often a sentence opens with however/moreover/furthermore and the
     rest, plus any sentence that stacks two of them; and **connector density** inside a paragraph,
     because a paragraph that hands the reader its shape in connectors is not carrying an argument.
  8. **Paragraphs that close by restating their opening** — a last sentence that repeats the
     paragraph's first sentence adds length and dilutes the point.
  9. **Long paragraphs with no short sentence** — ADVISORY ONLY. Reported in its own section, never
     counted as a flag, never part of the exit code and never mentioned by the hook. Sentence
     length follows the content; a short sentence added to quiet this note is a tic, and an easy
     place for a claim larger than the data to get in. Nobody is required to make it go away.
 10. **Closing sentences that promise more studies** — "further studies are needed" as the way to
     end. The first two are allowed; past that the manuscript ends the same way every time.
 11. **The file-level profile** — ADVISORY ONLY, and last in the list for that reason. Whole-file
     sentence statistics against the PROFILE ranges below: mean length, SD, CV, the share of short
     and long sentences, opener connectors, passive voice, hedges, ", and this"/", so" chains and
     ", -ing" tails. The table is printed beside the draft for comparison and nothing more: no row
     is counted as a flag, none reaches the exit code, and the hook never mentions it. Sentence
     length follows the content, and a sentence padded to reach a number is worse prose. The ranges
     are starting points, not measurements: `--profile FILE` replaces any of them for another
     field, and `--no-profile` drops the table.

Check 8 is the narrative half of the same job: in the Results a paragraph sets up what it will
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
                         [--fix] [--profile PATH | --no-profile]

    python style_lint.py draft.md --fix     # strip hidden characters in place, then lint the file

Exit codes: 0 nothing flagged, 1 something flagged, 2 bad usage or unreadable file.
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import unicodedata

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

# --- the file-level profile ---------------------------------------------------------------------
# Whole-file sentence statistics, printed beside the draft for comparison. ADVISORY ONLY: nothing
# here is counted as a flag, nothing here reaches the exit code, and the hook never mentions it.
# Sentence length follows the content, and a writer who pads sentences to reach a number has made
# the prose worse in the name of making it better.
#
# The ranges are starting points, not measurements of good prose. `--profile FILE` loads a JSON
# object of {"label": [low, high]} over this dict for the author's own field; `--no-profile` drops
# the table from the report. A lower bound of 99 means "no upper limit" and is printed that way.
PROFILE = {
    "mean sentence length": (22, 25),
    "sentence length sd": (10, 99),
    # sd/mean: below about 0.35 every sentence is close to the same length, which is what a
    # template produces. A starting point, not a target.
    "sentence length CV": (0.35, 99),
    "% sentences <12 words": (0, 12),
    "% sentences >35 words": (5, 18),
    "% opener connectors": (5, 15),
    "% passive": (20, 99),
    "% hedged": (12, 99),
    "% ', and this/, so'": (0, 1),
    "% ', -ing' tails": (0, 5),
}
MIN_PROFILE_SENTENCES = 20   # fewer sentences than this and a whole-file profile says nothing

# A paragraph frame that turns a Results section into a formula. One use is fine; the flag is for
# the same frame opening paragraph after paragraph.
FRAME = re.compile(
    r"^(?:we\s+(?:next|then|further|subsequently|also)|next,?\s+we)\s+"
    r"(?:asked|examined|investigated|tested|sought\s+to\s+\w+|assessed|determined|explored|"
    r"evaluated|wanted\s+to\s+\w+|wished\s+to\s+\w+)\s+(?:whether|if|how)\b", re.I)

# Connectors a sentence can open with. One per paragraph is a signpost; more is a substitute for
# the argument's own order.
MAX_CONNECTORS_PER_PARA = 1
CONNECTORS = (
    "Moreover", "Furthermore", "In addition", "Additionally", "Likewise", "Importantly",
    "Notably", "Mechanistically", "Nevertheless", "Overall", "However", "Further evidence",
    "At the clinical level", "Regarding", "Thus", "Indeed", "Interestingly", "Therefore",
    "Conversely", "Similarly", "In particular", "Consistently",
)
CONNECTOR = re.compile(r"^(?:" + "|".join(re.escape(c) for c in CONNECTORS) + r")\b")
PASSIVE = re.compile(r"\b(?:was|were|is|are|been|be)\s+\w+(?:ed|en)\b")
HEDGE = re.compile(r"\b(?:may|might|could|suggest\w*|appear\w*|likely|possibl\w*|potential\w*)\b",
                   re.I)
CHAIN = re.compile(r",\s+(?:and this|so)\s", re.I)
PARTICIPLE = re.compile(r",\s+(?:suggesting|indicating|providing|leading|resulting|highlighting|"
                        r"making|thereby|triggering|producing|demonstrating|reflecting)\b", re.I)

# A superlative or an absolute about the literature ("the largest trial", "the only study") reads
# as a claim about every study ever run. The paper can usually support the narrower claim.
#
# "The only" and "the first" have to land on a study, not on anything else: "body weight was the
# only systemic measure taken" is a statement about this study's design, and there is nothing to
# hedge. Only a study noun after them makes the sentence a claim about the literature.
STUDY_NOUN = (r"(?:stud(?:y|ies)|trials?|cohorts?|reports?|meta-analys[ie]s|analys[ie]s|RCTs?"
              r"|investigations?|papers?|series)")
ABSOLUTE = re.compile(r"\b(?:never|always|no (?:study|trial|data|evidence)"
                      r"|first to (?:show|report|demonstrate|describe|identify|find)"
                      r"|the (?:only|first) " + STUDY_NOUN + r"\b"
                      r"|the (?:largest|biggest|longest|first|earliest) (?:\w+ ){0,2}"
                      + STUDY_NOUN + r"\b)\b", re.I)
HEDGED = re.compile(r"\b(?:to our knowledge|we found|we are aware)\b", re.I)

# A closing sentence that answers the question with a call for more work.
ENDING = re.compile(r"\b(?:are|is) (?:needed|required)\b|\bneed (?:more|well|further)\b"
                    r"|\bfurther (?:studies|research)\b", re.I)
ENDING_ALLOWANCE = 2       # this many such closings are allowed before the rest are reported

# Conversational words -> short academic swap. The replacements stay short on purpose: a long one
# reads as machine-written in its own right. "drop it" means the sentence is better without it.
SPOKEN = {
    "cheap": "inexpensive / low-cost", "switches on": "activates", "switch on": "activate",
    "work against": "oppose", "works against": "opposes", "point to": "indicate",
    "make each other worse": "are mutually reinforcing", "goes back into": "is reabsorbed into",
    "behave": "function / differentiate", "so far": "to date",
    "do not have to": "are not necessarily", "does not have to": "is not necessarily",
    "doubted": "questioned whether", "a lot": "drop it", "big": "large",
    "comes from two sides": "has two lines of support",
    "for example": "drop it or use 'such as'",
}

# Five of the old spoken entries were never register swaps: the "academic" replacement asserts
# something the plain wording does not, so making it silently strengthens a claim the data may not
# carry. They are reported with what the swap would assert instead of being offered as a swap, and
# the sentence stays the author's to rewrite.
CLAIM = {
    "more as the dose rose":
        "the swap, \u201cin a dose-dependent manner\u201d, asserts a dose trend",
    "helped":
        "the swap, \u201cwas effective\u201d, asserts efficacy rather than an association",
    "tracked":
        "the swap, \u201cparalleled\u201d, asserts a correspondence",
    "point in the same direction":
        "the swap, \u201care consistent\u201d, asserts consistency the sentence has not shown",
    "make less":
        "the swap, \u201creduce the synthesis of\u201d, asserts a mechanism",
}

# Hidden Unicode: zero-width, bidi and tag characters that can carry a watermark and change nothing
# a reader sees. These are the only characters `--fix` rewrites. Character ranges from
# guillaumemeyer/watermarks-remover (text_unicode.py).
#
# Variation selectors (U+FE00-U+FE0F) are deliberately NOT in the set. They are ordinary text: they
# give an emoji its presentation, the plugin's own warning sign is U+26A0 U+FE0F, and stripping one
# corrupts a marker rather than cleaning a draft.
STRIP = ({0xAD, 0x34F, 0x61C, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x3164, 0xFEFF, 0xFFA0}
         | set(range(0x180B, 0x1810)) | set(range(0x200B, 0x2010)) | set(range(0x202A, 0x202F))
         | set(range(0x2060, 0x2070)) | set(range(0xFFF0, 0xFFFC)))
# Reported, never rewritten: a thin space in "5 mg" can be intended, and a Cyrillic letter that
# looks Latin may be the author's own keyboard. Greek, micro, plus-minus, greater-equal and the
# dashes are never touched.
ODD_SPACE = {0xA0, 0x1680, 0x202F, 0x205F, 0x3000} | set(range(0x2000, 0x200B))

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
# NEEDS-CITATION may carry the source the writer found on the web \u2014 ": PMID <id>", ": DOI <id>" or
# ": URL <url>". That suffix is part of the marker, not prose, and is dropped with it.
SOURCE_SUFFIX = r"(?:\s*:\s*(?:PMID|DOI|URL):?\s*\S+)?"
BARE_MARKER = re.compile(
    r"(?:\u26a0\ufe0f?\s*)?\b(?:NO-SOURCE\b|NEEDS-CITATION\b" + SOURCE_SUFFIX + r")")
# The marker vocabulary as one token, emoji included. The plugin's markers sit inline in the prose
# and the warning sign carries U+FE0F, so anything that rewrites characters must leave a marker
# token alone or it corrupts the marker and every marker line becomes a finding.
MARKER_TOKEN = re.compile(
    r"(?:\u26a0\ufe0f?\s*)?\b(?:AUTHOR-INPUT\b|NEEDS-CITATION\b" + SOURCE_SUFFIX
    + r"|NO-SOURCE\b|DISPUTED\b)")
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


def read_text(path):
    """The draft as text. Undecodable bytes are replaced rather than raised: this is a read."""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            return handle.read()
    except OSError as exc:
        sys.stderr.write("error: cannot read %s: %s\n" % (path, exc))
        raise SystemExit(2)


def read_sections(path):
    """[(title, [paragraph, ...])] with headings, tables, code and marker lines removed."""
    # Hidden characters are dropped for measurement only. Left in, a zero-width space splits a word
    # and a paragraph's word count, and the flag for it would be lost among the arithmetic.
    lines = "".join(c for c in read_text(path) if not is_hidden(ord(c))).splitlines()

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


def shorten(text, limit=120):
    return text if len(text) <= limit else text[:limit - 3] + "..."


# --- hidden and look-alike characters -----------------------------------------------------------

UNICODE_KINDS = {
    "hidden": "hidden character (watermark risk), removed by --fix",
    "odd space": "non-standard space, retype it as a normal space",
    "look-alike": "Cyrillic or fullwidth letter that passes for Latin, retype it",
}


def is_hidden(cp):
    """A character that changes nothing a reader sees and can carry a watermark."""
    return (cp in STRIP or 0xE0000 <= cp <= 0xE0FFF or 0xE000 <= cp <= 0xF8FF or cp >= 0xF0000
            or 0xFDD0 <= cp <= 0xFDEF or cp & 0xFFFE == 0xFFFE
            or unicodedata.category(chr(cp)) == "Cf")


def body_line(line):
    """Headings and blockquotes carry emoji: a heading's U+FE0F is not a watermark."""
    return bool(line.strip()) and not line.lstrip().startswith(("#", ">"))


def marker_parts(line):
    """[(is_marker, text)] so the plugin's own marker tokens can be left alone."""
    parts, last = [], 0
    for match in MARKER_TOKEN.finditer(line):
        if match.start() > last:
            parts.append((False, line[last:match.start()]))
        parts.append((True, match.group(0)))
        last = match.end()
    if last < len(line):
        parts.append((False, line[last:]))
    return parts


def unicode_issues(text):
    """[(line number, kind, character)] for hidden characters, odd spaces and look-alikes.

    Marker lines are not examined at all, and a marker token inside a sentence is skipped, so the
    plugin's own syntax is never reported as a character problem.
    """
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        if not body_line(line) or MARKER_LINE.match(line):
            continue
        for is_marker, segment in marker_parts(line):
            if is_marker:
                continue
            for char in sorted(set(segment)):
                cp = ord(char)
                if is_hidden(cp):
                    kind = "hidden"
                elif cp in ODD_SPACE:
                    kind = "odd space"
                elif 0x400 <= cp <= 0x4FF or 0xFF01 <= cp <= 0xFF5E:
                    kind = "look-alike"
                else:
                    continue
                found.append((number, kind, "U+%04X %s \u00d7%d"
                              % (cp, unicodedata.name(char, "?"), segment.count(char))))
    return found


def strip_hidden(text):
    """Drop the hidden characters from body lines, and leave every other byte alone.

    A marker token is copied through untouched: its emoji, its spelling and anything inside it are
    the pipeline's syntax, not prose to clean.
    """
    out = []
    for line in text.split("\n"):
        if not body_line(line):
            out.append(line)
            continue
        out.append("".join(part if is_marker
                           else "".join(c for c in part if not is_hidden(ord(c)))
                           for is_marker, part in marker_parts(line)))
    return "\n".join(out)


def fix_file(path):
    """Strip hidden characters from the file in place. Returns how many characters went."""
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        sys.stderr.write("error: cannot read %s: %s\n" % (path, exc))
        raise SystemExit(2)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        # Rewriting around undecodable bytes would corrupt them, so this one is a human's job.
        sys.stderr.write("error: %s is not valid UTF-8 (%s); fix it by hand\n" % (path, exc))
        raise SystemExit(2)
    new = strip_hidden(text)
    if new != text:
        try:
            with open(path, "wb") as handle:
                handle.write(new.encode("utf-8"))
        except OSError as exc:
            sys.stderr.write("error: cannot write %s: %s\n" % (path, exc))
            raise SystemExit(2)
    return len(text) - len(new)


# --- the file-level profile ---------------------------------------------------------------------

def profile(sections, spec):
    """(rows, sentence count): rows are (label, value, (low, high)) in PROFILE order."""
    sents = [s for _, paragraphs in sections for p in paragraphs for s in sentences(p)
             if len(words(s)) > 2]
    count = len(sents)
    if count < MIN_PROFILE_SENTENCES:
        return [], count
    lengths = [len(words(s)) for s in sents]
    mean = sum(lengths) / float(count)
    spread = stdev(lengths)

    def share(keep):
        return 100.0 * sum(1 for s in sents if keep(s)) / count

    values = {
        "mean sentence length": mean,
        "sentence length sd": spread,
        "sentence length CV": (spread / mean) if mean else 0.0,
        "% sentences <12 words": 100.0 * sum(1 for n in lengths if n < 12) / count,
        "% sentences >35 words": 100.0 * sum(1 for n in lengths if n > 35) / count,
        "% opener connectors": share(lambda s: bool(CONNECTOR.match(s))),
        "% passive": share(lambda s: bool(PASSIVE.search(s))),
        "% hedged": share(lambda s: bool(HEDGE.search(s))),
        "% ', and this/, so'": share(lambda s: bool(CHAIN.search(s))),
        "% ', -ing' tails": share(lambda s: bool(PARTICIPLE.search(s))),
    }
    return [(label, values[label], bounds) for label, bounds in spec.items()], count


def load_profile(path):
    """The built-in PROFILE with the benchmarks in a JSON file laid over it."""
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        sys.stderr.write("error: cannot read the profile %s: %s\n" % (path, exc))
        raise SystemExit(2)
    if not isinstance(data, dict):
        sys.stderr.write("error: %s must hold a JSON object of {\"label\": [low, high]}\n" % path)
        raise SystemExit(2)
    spec = dict(PROFILE)
    for label, bounds in data.items():
        if label not in PROFILE:
            # A label this version does not have is a typo or a newer file, and either way it would
            # be dropped without a word, which is the one thing a profile must not do.
            sys.stderr.write("error: %s has no benchmark called %r. The labels are: %s\n"
                             % (path, label, "; ".join(PROFILE)))
            raise SystemExit(2)
        if (not isinstance(bounds, (list, tuple)) or len(bounds) != 2
                or not all(isinstance(v, (int, float)) for v in bounds)):
            sys.stderr.write("error: %s: %r needs [low, high] as two numbers\n" % (path, label))
            raise SystemExit(2)
        low, high = float(bounds[0]), float(bounds[1])
        if low > high:
            sys.stderr.write("error: %s: %r has low %g above high %g\n" % (path, label, low, high))
            raise SystemExit(2)
        spec[label] = (low, high)
    return spec


# --- the checks --------------------------------------------------------------------------------

def check(sections, pairs, text, spec):
    """Every check over the parsed sections: a dict with one list per report section."""
    found = {key: [] for key in ("admin", "unicode", "phrases", "spoken", "absolute", "rhythm",
                                 "story", "advisory", "openers", "connectors", "transitions",
                                 "endings", "profile", "triplets", "claim")}
    found["unicode"] = unicode_issues(text)
    found["profile_sentences"] = 0

    compiled = [(p, r, re.compile(r"(?<!\w)" + re.escape(p).replace(r"\ ", r"\s+") + r"(?!\w)",
                                 re.I)) for p, r in pairs]
    spoken = [(w, fix, re.compile(r"(?<!\w)" + re.escape(w).replace(r"\ ", r"\s+") + r"(?!\w)",
                                  re.I)) for w, fix in SPOKEN.items()]
    claims = [(w, why, re.compile(r"(?<!\w)" + re.escape(w).replace(r"\ ", r"\s+") + r"(?!\w)",
                                  re.I)) for w, why in CLAIM.items()]
    endings = []

    for title, paragraphs in sections:
        all_sentences, opening, framed = [], {}, []
        for index, paragraph in enumerate(paragraphs, 1):
            sents = sentences(paragraph)
            all_sentences.extend(sents)
            if sents and FRAME.search(sents[0]):
                framed.append(index)
            lengths = [len(words(s)) for s in sents]

            for phrase, replacement, pattern in compiled:
                for found_phrase in pattern.finditer(paragraph):
                    found["phrases"].append((title, index, found_phrase.group(0), replacement))

            connector_sentences = []
            for sent in sents:
                for pattern, why in ADMIN:
                    if pattern.search(sent):
                        found["admin"].append((title, index, shorten(sent), why))
                        break            # one flag per sentence is enough to go and look

                for word, replacement, pattern in spoken:
                    hit = pattern.search(sent)
                    if hit:
                        found["spoken"].append((title, index, hit.group(0), replacement,
                                                shorten(sent)))

                for word, why, pattern in claims:
                    hit = pattern.search(sent)
                    if hit:
                        found["claim"].append((title, index, hit.group(0), why, shorten(sent)))

                if ABSOLUTE.search(sent) and not HEDGED.search(sent):
                    found["absolute"].append((title, index, shorten(sent)))

                if CONNECTOR.match(sent):
                    connector_sentences.append(sent)

            if len(connector_sentences) > MAX_CONNECTORS_PER_PARA:
                found["connectors"].append(
                    (title, index, "%d of %d sentences open with a connector (max %d): \u201c%s\u201d"
                     % (len(connector_sentences), len(sents), MAX_CONNECTORS_PER_PARA,
                        shorten(connector_sentences[MAX_CONNECTORS_PER_PARA], 80))))

            count = len(TRIPLET.findall(paragraph))
            if count:
                found["triplets"].append((title, index, count))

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
                    found["rhythm"].append((title, index, len(sents), mean, spread,
                                            "; ".join(notes)))

                opening_words = content_words(sents[0])
                closing_words = content_words(sents[-1])
                shared = opening_words & closing_words
                smaller = min(len(opening_words), len(closing_words))
                if smaller and len(shared) >= RESTATE_SHARED \
                        and len(shared) / float(smaller) >= RESTATE_OVERLAP:
                    found["story"].append((title, index,
                                           "closes by restating its opening (%d of %d words "
                                           "repeat)" % (len(shared), smaller)))

            if len(sents) >= LANDING_SENTENCES and min(lengths) >= SHORT_SENTENCE:
                found["advisory"].append((title, index,
                                          "no short sentence: the shortest of %d is %d words"
                                          % (len(sents), min(lengths))))

            if sents and ENDING.search(sents[-1]):
                endings.append((title, index, shorten(sents[-1])))

            previous = None
            for sent in sents:
                first = words(sent)[0].strip(",;:").lower() if words(sent) else ""
                if first:
                    opening[first] = opening.get(first, 0) + 1
                    if first == previous:
                        found["openers"].append(
                            (title, "two in a row open with \u201c%s\u201d" % first))
                    previous = first

        for word, n in sorted(opening.items()):
            if n >= OPENER_REPEATS:
                found["openers"].append(
                    (title, "\u201c%s\u201d opens %d sentences" % (word, n)))

        if len(framed) >= FRAME_REPEATS:
            found["openers"].append((title, "paragraphs %s all open with the \u201cwe next asked "
                                             "whether\u201d frame: a formula; set each one up in "
                                             "its own words"
                                      % ", ".join(str(i) for i in framed)))

        if all_sentences:
            opens = 0
            for sent in all_sentences:
                tokens = [w.strip(",;:").lower() for w in words(sent)[:2]]
                if tokens and tokens[0] in TRANSITIONS:
                    opens += 1
                    if len(tokens) > 1 and tokens[1] in TRANSITIONS:
                        found["transitions"].append((title, "stacked: \u201c%s %s\u201d"
                                                     % (tokens[0], tokens[1])))
            ratio = opens / float(len(all_sentences))
            if ratio > TRANSITION_RATIO:
                found["transitions"].append(
                    (title, "%d of %d sentences open with a transition (%.0f%%)"
                     % (opens, len(all_sentences), ratio * 100)))

    # The first ENDING_ALLOWANCE closings are ordinary in a paper; past that the ending is a habit.
    for number, (title, index, sentence) in enumerate(endings):
        found["endings"].append((title, index, sentence, number >= ENDING_ALLOWANCE))

    rows, count = profile(sections, spec)
    found["profile_sentences"] = count
    for label, value, (low, high) in rows:
        found["profile"].append((label, value, low, high, low <= value <= high))
    return found


def flag_count(found):
    """How many flags the report counts: everything except the advisory notes."""
    return (len(found["admin"]) + len(found["unicode"]) + len(found["phrases"])
            + len(found["spoken"]) + len(found["claim"]) + len(found["absolute"])
            + len(found["rhythm"])
            + len(found["openers"]) + len(found["connectors"]) + len(found["transitions"])
            + len(found["story"])
            + sum(1 for row in found["endings"] if row[3]))


# --- the report --------------------------------------------------------------------------------

def range_text(low, high):
    return "%g\u2013%g" % (low, high) if high < 99 else "%g or more" % low


def draft_fingerprint(path):
    """The SHA-256 of the draft's bytes, so a reader can tell whether this report still describes it.

    A report is written after an edit, but nothing guarantees it is rewritten after the NEXT one:
    the hook that reruns this script fires on the Edit, Write and MultiEdit tools, so a draft
    changed by a shell command moves on without it. Comparing modification times is not enough —
    copying a draft, or restoring it, moves its mtime without changing a word, and a stale report
    can carry a time later than the draft it does not describe. The content hash cannot drift.
    """
    try:
        with open(path, "rb") as handle:
            return hashlib.sha256(handle.read()).hexdigest()
    except OSError:
        return ""


def write_report(path, draft, sections, found, phrase_count, profile_note):
    flags = flag_count(found)
    out = []
    add = out.append

    add("# Style report")
    add("")
    add("- Draft: %s  \u00b7  Checked: %s" % (os.path.basename(draft),
                                              datetime.date.today().isoformat()))
    add("- Draft SHA-256 when this ran: `%s`" % (draft_fingerprint(draft) or "unreadable"))
    add("- Sections read: %d  \u00b7  Phrases in the list: %d  \u00b7  Spoken words: %d  "
        "\u00b7  Claim warnings: %d"
        % (len(sections), phrase_count, len(SPOKEN), len(CLAIM)))
    add("- Profile: %s" % profile_note)
    add("- Flags: %d  (%d note-to-self, %d character, %d phrase, %d spoken, %d claim warning, "
        "%d absolute claim, %d rhythm, %d opener, %d connector, %d transition, %d narrative, "
        "%d ending)"
        % (flags, len(found["admin"]), len(found["unicode"]), len(found["phrases"]),
           len(found["spoken"]), len(found["claim"]), len(found["absolute"]), len(found["rhythm"]),
           len(found["openers"]), len(found["connectors"]), len(found["transitions"]),
           len(found["story"]), sum(1 for row in found["endings"] if row[3])))
    if found["advisory"] or found["profile"]:
        add("- Advisory, not counted as flags: %d note(s) on sentence length, and the file-level "
            "profile (%d of %d measures outside their ranges)"
            % (len(found["advisory"]), sum(1 for row in found["profile"] if not row[4]),
               len(found["profile"])))
    add("")
    add("**Check the hash above before you act on anything here.** Hash the draft as it is now; if "
        "it does not match, the draft changed after this report was written and every line below "
        "describes prose that may no longer be there. Line numbers, counts and the file-level "
        "profile are all computed from the text as it then stood. Rerun this script, or judge the "
        "style by reading the draft, but do not act on a report whose hash has moved.")
    add("")
    add("Everything below the first section is a place to look, not an error, and the thresholds "
        "are at the end so you can disagree with them. **The first section is different:** "
        "unmarked administrative text is a submission defect, because no marker count catches it.")
    add("")

    add("## Notes to self and administrative text")
    add("")
    if found["admin"]:
        add("Sentences that read as workflow talk rather than as manuscript prose, and that carry "
            "**no marker** \u2014 so nothing else in this pipeline would catch them and they would "
            "reach a journal as written. Either delete each one or put it behind a marker.")
        add("")
        add("| Section | Para | Sentence | Why it was flagged |")
        add("|---|---|---|---|")
        for title, index, sent, why in found["admin"]:
            add("| %s | %d | %s | %s |" % (title, index, sent.replace("|", "\\|"), why))
    else:
        add("None. Nothing in the draft reads as a note to self.")
    add("")

    add("## Characters that are not what they look like")
    add("")
    if found["unicode"]:
        add("| Line | Kind | Character |")
        add("|---|---|---|")
        for number, kind, what in found["unicode"]:
            add("| %d | %s | %s |" % (number, UNICODE_KINDS[kind], what))
        add("")
        add("A hidden character carries a watermark and is invisible, so no other check can see it: "
            "`--fix` removes those and nothing else. Odd spaces and look-alike letters are reported "
            "only. A thin space in \"5 mg\" can be deliberate, and a Cyrillic letter may be the "
            "author's own keyboard, so each of those needs a look before it is retyped.")
    else:
        add("None. Every character is the one it looks like.")
    add("")

    add("## Phrases to replace")
    add("")
    if found["phrases"]:
        add("| Section | Para | Found | Instead |")
        add("|---|---|---|---|")
        for title, index, found_phrase, replacement in found["phrases"]:
            add("| %s | %d | %s | %s | " % (title, index, found_phrase, replacement))
    else:
        add("None.")
    add("")

    add("## Spoken words to swap")
    add("")
    if found["spoken"]:
        add("Conversational words, in a sentence that has to read as a paper.")
        add("")
        add("| Section | Para | Found | Instead | Sentence |")
        add("|---|---|---|---|---|")
        for title, index, word, replacement, sent in found["spoken"]:
            add("| %s | %d | %s | %s | %s |"
                % (title, index, word, replacement, sent.replace("|", "\\|")))
    else:
        add("None.")
    add("")

    add("### Register that is fine, but the academic swap would claim more")
    add("")
    if found["claim"]:
        add("These read as conversation, but the textbook replacement is not a style fix: it makes "
            "the sentence assert something the plain wording does not. Keep the plain wording, or "
            "rewrite the sentence so the data carry the claim. The swap is not offered.")
        add("")
        add("| Section | Para | Found | What the swap would assert | Sentence |")
        add("|---|---|---|---|---|")
        for title, index, word, why, sent in found["claim"]:
            add("| %s | %d | %s | %s | %s |"
                % (title, index, word, why, sent.replace("|", "\\|")))
    else:
        add("None.")
    add("")

    add("## Absolute claims without a hedge")
    add("")
    if found["absolute"]:
        add("| Section | Para | Sentence |")
        add("|---|---|---|")
        for title, index, sent in found["absolute"]:
            add("| %s | %d | %s |" % (title, index, sent.replace("|", "\\|")))
        add("")
        add("An absolute about the literature claims every study ever run. Either hedge it (\"to "
            "our knowledge\", \"we found\", \"few studies\") or name the comparison the data "
            "support.")
    else:
        add("None.")
    add("")

    add("## Sentence-length variation")
    add("")
    if found["rhythm"]:
        add("| Section | Para | Sentences | Mean | SD | Note |")
        add("|---|---|---|---|---|---|")
        for title, index, n, mean, spread, note in found["rhythm"]:
            add("| %s | %d | %d | %.1f | %.1f | %s |" % (title, index, n, mean, spread, note))
    else:
        add("Nothing flagged.")
    add("")

    add("## Narrative rhythm")
    add("")
    if found["story"]:
        add("| Section | Para | What was flagged |")
        add("|---|---|---|")
        for title, index, note in found["story"]:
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
    if found["advisory"]:
        add("| Section | Para | Note |")
        add("|---|---|---|")
        for title, index, note in found["advisory"]:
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
    if found["openers"]:
        for title, note in found["openers"]:
            add("- **%s** \u2014 %s" % (title, note))
    else:
        add("Nothing flagged.")
    add("")

    add("## Connector density, paragraph by paragraph")
    add("")
    if found["connectors"]:
        add("| Section | Para | Note |")
        add("|---|---|---|")
        for title, index, note in found["connectors"]:
            add("| %s | %d | %s |" % (title, index, note.replace("|", "\\|")))
        add("")
        add("A paragraph that opens more than one sentence with a connector hands the reader the "
            "argument's shape instead of making it. One signpost per paragraph is enough; the "
            "order of the sentences should carry the rest.")
    else:
        add("Nothing flagged.")
    add("")

    add("## Transition words")
    add("")
    if found["transitions"]:
        for title, note in found["transitions"]:
            add("- **%s** \u2014 %s" % (title, note))
    else:
        add("Nothing flagged.")
    add("")

    add("## Closing sentences that promise more studies")
    add("")
    if found["endings"]:
        add("| Section | Para | Closing sentence | Verdict |")
        add("|---|---|---|---|")
        for title, index, sentence, repeated in found["endings"]:
            add("| %s | %d | %s | %s |" % (title, index, sentence.replace("|", "\\|"),
                                           "repeated" if repeated else "allowed"))
        add("")
        add("The first %d are allowed; a paper often does end on what is still open. Past that the "
            "manuscript ends the same way every time, which reads as a formula. Name the experiment "
            "that would answer the question, or end on what the data do support."
            % ENDING_ALLOWANCE)
    else:
        add("None.")
    add("")

    add("## The file-level profile (advisory, never counted)")
    add("")
    if found["profile"]:
        add("Whole-file sentence statistics, printed beside the draft for comparison. **Nothing "
            "here is a flag**: these numbers are not in the count above, not in the exit code and "
            "not in the hook. Sentence length follows the content, and a sentence written to reach "
            "a number is worse prose, so read a row that sits outside its range as a question "
            "about the draft, never as a task. `--profile` takes a JSON file of {\"measure\": "
            "[low, high]} for another field, and `--no-profile` drops the table.")
        add("")
        add("| Measure | This draft | Benchmark | Verdict |")
        add("|---|---|---|---|")
        for label, value, low, high, ok in found["profile"]:
            add("| %s | %.1f | %s | %s |"
                % (label, value, range_text(low, high), "ok" if ok else "outside"))
    else:
        add("Not profiled: %d sentences, and a whole-file profile needs %d. An average over a "
            "handful of sentences says nothing about the draft."
            % (found["profile_sentences"], MIN_PROFILE_SENTENCES))
    add("")

    add("## Three-item lists (counted, not flagged)")
    add("")
    if found["triplets"]:
        per_section = {}
        for title, _, count in found["triplets"]:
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
    add("| Formula opener | %d or more paragraphs in a section open with \u201cwe next asked "
        "whether\u201d or a close variant |" % FRAME_REPEATS)
    add("| Restating close | last sentence repeats at least %d content words of the first, and "
        "%.0f%% of the shorter one |" % (RESTATE_SHARED, RESTATE_OVERLAP * 100))
    add("| No short sentence (advisory, never counted) | paragraph of %d or more sentences, "
        "shortest is %d words or more |"
        % (LANDING_SENTENCES, SHORT_SENTENCE))
    add("| Transition density | above %.0f%% of sentences |" % (TRANSITION_RATIO * 100))
    add("| Connector density | more than %d sentence-opening connectors in one paragraph |"
        % MAX_CONNECTORS_PER_PARA)
    add("| Absolute claim | any absolute about the literature with no hedge in the same sentence |")
    add("| Closing calls for more work | more than %d in the manuscript |" % ENDING_ALLOWANCE)
    add("| Claim warning | any phrase in the CLAIM table; reported with what the swap would "
        "assert, never offered as a swap |")
    add("| Hidden, odd or look-alike characters | any, line by line; only hidden ones are fixed |")
    add("| Profile (advisory, never counted) | whole file, %d sentences or more, against the "
        "ranges printed above |" % MIN_PROFILE_SENTENCES)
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
    parser.add_argument("--fix", action="store_true",
                        help="remove hidden Unicode characters from the draft in place, then lint "
                             "the fixed file")
    parser.add_argument("--profile", metavar="PATH",
                        help="JSON file of {\"measure\": [low, high]} laid over the built-in "
                             "PROFILE benchmarks")
    parser.add_argument("--no-profile", action="store_true", help="skip the file-level profile")
    args = parser.parse_args()

    if args.fix:
        print("Hidden characters removed from %s: %d" % (args.draft, fix_file(args.draft)))

    if args.no_profile:
        spec, note = {}, "skipped (--no-profile)"
    elif args.profile:
        spec, note = load_profile(args.profile), "%s, laid over the built-in benchmarks" % args.profile
    else:
        spec, note = dict(PROFILE), "built-in benchmarks"

    pairs = load_phrases(args.ai_phrases)
    sections = read_sections(args.draft)
    if args.section:
        needle = args.section.lower()
        sections = [s for s in sections if needle in s[0].lower()]
        if not sections:
            sys.stderr.write("error: no section name contains %r\n" % args.section)
            return 2

    found = check(sections, pairs, read_text(args.draft), spec)
    out = args.out or os.path.join(os.path.dirname(os.path.abspath(args.draft)),
                                   "style-report.md")
    flags = write_report(out, args.draft, sections, found, len(pairs), note)

    print("Style report: %s" % out)
    if found["admin"]:
        print("  NOTE-TO-SELF TEXT  %4d   unmarked, would ship as written" % len(found["admin"]))
    if not args.quiet:
        print("  sections read      %4d" % len(sections))
        print("  phrases in list    %4d" % len(pairs))
        print("  characters         %4d   hidden, odd spaces, look-alikes" % len(found["unicode"]))
        print("  phrase flags       %4d" % len(found["phrases"]))
        print("  spoken flags       %4d" % len(found["spoken"]))
        print("  claim warnings     %4d   swap would overclaim" % len(found["claim"]))
        print("  absolute claims    %4d" % len(found["absolute"]))
        print("  rhythm flags       %4d" % len(found["rhythm"]))
        print("  opener flags       %4d" % len(found["openers"]))
        print("  connector flags    %4d" % len(found["connectors"]))
        print("  transition flags   %4d" % len(found["transitions"]))
        print("  narrative flags    %4d" % len(found["story"]))
        print("  ending flags       %4d" % sum(1 for row in found["endings"] if row[3]))
        print("  profile notes      %4d   of %d measures, not counted"
              % (sum(1 for row in found["profile"] if not row[4]), len(found["profile"])))
        print("  advisory notes     %4d   not counted" % len(found["advisory"]))
    print("  %s" % ("nothing flagged" if not flags else "%d flags in total" % flags))
    return 1 if flags else 0


if __name__ == "__main__":
    sys.exit(main())
