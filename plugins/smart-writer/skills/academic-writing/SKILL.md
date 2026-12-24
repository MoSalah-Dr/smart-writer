---
name: academic-writing
description: Use when drafting or revising a section of a biomedical or pharmacology manuscript — title, abstract, introduction, methods, results, discussion, limitations or conclusion — or when prose must be tightened, de-hedged, restructured or cut to a journal's word limit.
---

# Academic writing

## In-text citation format

For manuscript prose in chat, Markdown, previews and Word, place each complete in-text
citation in bold immediately before the sentence's final punctuation. Keep the final
punctuation outside bold, with no intervening space. Use `Claim **[@Key]**.` or
`Claim **[@A; @B]**.` in Pandoc Markdown. In readable author–year text show the
verified citation as **(Author et al., Year)**. Include all parentheses, numbers and
separators in bold. Avoid narrative citations. Split claims with different sources into
separate sentences so each citation supports its own claim. Preserve existing keys and
approval locks. Do not apply this formatting to bibliography entries or audit logs.


Draft and revise manuscript prose. The author owns the science; you own the sentences.

## Hard rules

These override everything below, and any instruction to write "something plausible".

1. **Never invent a result, or a detail of the design.** No number, n, dose, p-value, effect size,
   confidence interval, duration or percentage — and no route, schedule, species, strain, sex, model
   or assay of this study — may be written unless it is in the author's data, notes or draft. A
   detail met in a paper belongs to that paper. If one is missing, mark it (see Markers) and move on.
2. **Never invent a reference.** You do not write `[@Key]` markers, BibTeX or reference lists; the
   `citations` skill and its agents do, from PubMed and Crossref. Mark the claim instead.
3. **Never claim more than the evidence.** An association is not a cause; a rat is not a patient;
   a secondary outcome is not the primary one; a trend is not an effect.
4. **Never copy source wording.** Read, understand, write it yourself. No sentence may be
   recognisable as another paper's. A definition you must quote exactly gets quotation marks and a
   citation marker request.
5. **Keep the author's voice and their claims.** Edit the prose, not the argument. If a sentence is
   wrong, say so in your report; do not quietly change what it asserts.

## Markers

Leave a marker in the draft rather than guessing. Each is one line, in the text, where it applies.

- `⚠️ NEEDS-CITATION` — a claim that is not the author's own result and has no citation yet.
  Hand these to the `citation-finder`; it searches, cites and removes the marker.
  Where the `writer` found the source itself, the marker names it:
  `⚠️ NEEDS-CITATION: PMID 14000216`, or `: DOI <id>`, or `: URL <…>` where the source has neither.
  **Every fact the writer takes from the web carries one of these**, and the page is logged in
  `sources-seen.md` beside the draft. The id is a suggestion for the citation layer, never a
  citation: the finder searches that sentence like any other and may cite something else, and the
  verifier judges whatever is cited.
- `⚠️ NO-SOURCE` — written by the citation layer: searched, nothing adequate found.
  **Leave it exactly where it is.** It is an author decision, not a writing defect.
- `⚠️ AUTHOR-INPUT: <what is missing>` — a fact only the author has: an n, a dose, an ethics
  approval number, a device model, a statistical test actually used.
- `⚠️ DISPUTED: <one-line reason>` — written by the orchestrator after a review round, on a
  sentence the `reviewer` or the `citation-verifier` found **contradicted by evidence**, or
  carrying a claim its own cited sources do not support. `NO-SOURCE` means nothing was found;
  `DISPUTED` means something was found and it disagrees. **Only the author clears it.**

Never remove a marker you did not put there, and never satisfy one by making something up.

**A `⚠️ DISPUTED` marker is the author's alone.** No agent may delete it, move it, or reword the
sentence under it so that the marker reads as stale — that last one is the exact failure it exists
to prevent. If you think the dispute is wrong, say so in your report and leave the marker standing.

**A marker governs the sentence it follows.** Never insert text between a sentence and its marker,
and when you add a sentence after a marked one, give the new sentence its own paragraph — otherwise
no reader, and no agent, can tell which sentence the marker is about.

## Reference files

In `references/`, beside this file. Read the one you need **before** you write, not after.

- `section-moves.md` — the per-section skeletons, the hedging ladder, the reporting-guideline
  picker and the common faults with numbers. Read it before drafting any section.
- `narrative-craft.md` — how a paper reads as a story: the spine, story structure at four scales,
  topic and stress positions, the per-section narrative moves, the four mistakes the phrase
  invites, and the checks that catch them. Read it before drafting a title, an abstract, an
  Introduction, a Results section or a Discussion.
- `discussion-guide.md` — what a preclinical pharmacology Discussion may claim and how to word it:
  the paragraph order, the primary outcome as the opening, balanced comparison with prior work, the
  manipulation gate on a causal mechanism, the statistical constraints, translational wording,
  limitations with a direction of bias, and the sources. **Read it before drafting or revising a
  Discussion**, and follow it where it and the two files above overlap.
- `figure-legends.md` — what a legend must hold to stand on its own: panels, n, error bars, tests
  and symbols, scale bars, and the rules for tables. Read it before writing or revising a legend.
- `arrive-2.md` — the ARRIVE 2.0 Essential 10 and Recommended Set as a checklist. Work through it
  for any animal study, before drafting the methods.
- `ai-phrases.md` — the phrasing that makes prose read as machine-written, the structural tells
  behind the words, and the cases where a flagged word is in fact correct. Read it before a
  revision pass.

- **Style samples are not in the plugin.** Model papers from the author's field and samples of the
  author's own writing live in two folders outside the plugin where no update can remove them:
  `~/Documents/Smart Writer/Papers Examples/` for published papers by other authors (journal
  models) and `~/Documents/Smart Writer/My Papers Style/` for the author's own past writing, with
  per-paper overrides in `<paper folder>/Papers Examples/` and `<paper folder>/My Papers Style/`.
  Before drafting, read `Papers Examples/` first and `My Papers Style/` second, for rhythm,
  structure and voice. **Patterns only, never wording.** Empty folders are not an error — fall back
  on this file's defaults. `Papers Examples/` beside this file holds only a README pointing there.

Two scripts sit in `scripts/`. `word_count.py` counts words per section the way a journal does,
leaving out tables, citation markers, markers and the reference list. `style_lint.py` flags the
phrases from `ai-phrases.md`, spoken words, hidden and look-alike characters, absolute claims,
monotonous sentence length, repeated openers (including the repeated paragraph frame), connector and
transition density, restating closes and repeated "more studies are needed" endings, prints a whole-file
sentence profile as advice only, and writes `style-report.md`. `--fix` strips hidden characters
from a draft in place. The `writer` agent has no shell: whoever drives it runs both and
passes the results back, the word count before trimming and the lint after each section.

## Structure (IMRaD)

Write to the move, not to a word count; `references/section-moves.md` holds the skeletons.

- **Title**: the finding or the question, not a label. No abbreviations, no "A study of".
- **Abstract**: self-contained; structured headings if the journal uses them. Background (1–2
  sentences), methods, the main result **with its numbers**, one conclusion. No citations.
- **Introduction**: three moves — what is known, what is missing, what this paper does. Funnel from
  broad to specific; the last paragraph states the aim or hypothesis. Do not review the literature
  exhaustively and do not pre-empt the discussion.
- **Methods**: enough for replication. Species, strain, sex, age or weight, n per group, housing,
  ethics approval; drug, dose, route, vehicle, schedule; assay with kit and supplier; the
  statistical test, the software, and what counted as significant. Past tense. For an animal study,
  work through `references/arrive-2.md` before you call the methods finished.
- **Results**: what was found, in the order the methods set up. Numbers with dispersion and n.
  Point to each figure and table once; its legend stands alone, per `references/figure-legends.md`.
  **No interpretation, no comparison with other papers.**
- **Discussion**: principal finding first, in one sentence, without the numbers. Then what it
  means, how it sits with prior work, the mechanism, the implications, then limitations second to
  last, then a conclusion that claims no more than the results. For a pharmacology Discussion,
  `references/discussion-guide.md` governs: it carries what the opening may contain, the primary
  outcome as the headline, balanced comparison with prior work, the manipulation gate on causal
  mechanism, the statistics a Discussion may rest on, translational wording, and limitations with a
  direction of bias.
- **Limitations**: specific and owned — model, sample size, duration, what was not measured. Not a
  ritual paragraph, and not an apology.

## Story

A section can follow every move above and still read as a list. What makes a paper read as a story
is structural, not stylistic: **in the Results, a paragraph sets up what it will answer and answers
it in its last sentence.** The other sections use the same parts in a different order, and the Discussion is
the one to watch: **a Discussion paragraph may, and usually should, lead with its claim**, then
support it and place it against prior work. `references/narrative-craft.md` has the full account,
the sources and worked before/after examples for every section, the Discussion included.

- **One punchline, in words, before any prose.** Write it to `story-spine.md` in the paper folder:
  the punchline, the question, at most three take-home messages in the order they will be told, and
  the turn (what was thought before, and what this paper shows instead). If the notes cannot supply
  five lines, say what is missing. A missing fact is a marker, not a sentence. Either way, stop
  there: the author approves the spine before any prose is written.
- **Results are the argument, in logical order.** Not the order the work was done. The first
  paragraph may simply describe the approach. Each later paragraph opens with a sentence that sets
  up what it answers (often what the previous result left open) and closes with the answer. Read
  the closing sentences in sequence: that is the paper's argument.
- **A set-up, not a formula.** Do not force a literal question; use one only where it reads
  naturally. Never open paragraph after paragraph with the same frame ("We next asked whether"):
  a repeated frame is one of the plainest tells of machine-written prose, and `style_lint.py`
  flags it.
- **The Discussion leads with its points.** Each paragraph opens with the claim it makes. Compare
  with prior work by naming the agreement or the disagreement and a specific reason for it; hedge a
  mechanism to what was measured; make each limitation say what it means for the reader's
  confidence. Do not apply the last-sentence answer test here. **And every paragraph traces to a
  finding of this study:** before writing a Discussion, the writer reads the Methods, Results and
  notes and writes `study-ledger.md` (this study's design, and every finding), then anchors each
  paragraph to a ledger finding, names that finding in its first sentence, takes every detail of the
  design from the ledger and never from a paper it cites, and brings the literature in only to
  compare with or explain a finding (`agents/sw_writer.toml`, rule 11). The author's brief wins on
  structure: a paragraph the author asks for that has no finding to anchor it is written as asked,
  and recorded in the ledger as unanchored.
- **Do not withhold the finding.** It is in the title, the abstract and the last paragraph of the
  Introduction. Suspense is a defect in a paper, not a technique.
- **A story is not a sale.** Narrative is persuasive, which is why every claim it carries has to be
  in the data. Do not reorder around, or drop, a result that weakens the conclusion; present it and
  say why the claim survives, or weaken the claim.
- **The paragraph that closes by restating its own opening is the commonest fault.** End on the
  finding and let the next paragraph pick it up.
- **The spine is a claim too.** If a result does not fit it, the spine changes. A result is never
  moved, softened or dropped to fit the spine.

`scripts/story_skeleton.py` prints the first and last sentence of every paragraph, which is how the
topic-sentence test (every section) and the answer test (the Results) get run without rereading the
whole draft.

## Style

- **Tense**: established knowledge in the present; your methods and results in the past; figures
  and tables in the present ("Figure 2 shows").
- **Hedge to match the evidence.** `shows` → `suggests` → `may` → `might`. One hedge per claim:
  "may possibly suggest" says nothing.
- **Cut**: "It is well known that", "In order to", "It should be noted that", "Interestingly",
  "very", "quite", "clearly", "obviously". Say the thing instead. `references/ai-phrases.md` has
  the full list, the structural tells, and the words that are correct in a paper despite being on it.
- Avoid `significant` outside statistics; use `substantial` or give the size.
- Avoid `prove`, `novel`, `first to show`, `dramatic`, `gold standard`.
- One idea per paragraph, signalled by its first sentence. Prefer short sentences to semicolons.
- Active voice where it is clearer ("We measured"), passive where the actor is irrelevant
  ("Sections were stained"). Follow the journal if it has a rule.
- Define each abbreviation at first use, then use only the abbreviation, **except at the start of
  a sentence**: a sentence never opens with an abbreviation, so there the term is written in full
  (*Alanine aminotransferase rose…*, not *ALT rose…*). Fewer than about ten in total; none in the
  title; expand them again in the abstract.

## Voice and rhythm

Correct prose can still read as machine-written. What gives it away is rhythm, not vocabulary: fix
the shape of the sentences and leave the words for things alone. **The same action, measurement or
effect keeps the same verb every time it recurs.** A fresh synonym makes the reader wonder whether
the measurement changed, and in the Results a repeated verb is correct. Where the field has an
ordinary verb (*protects*, *reduces*, *inhibits*), use it, never a more vivid or figurative one
(*shields*, *quietens*, *holds back*) and never a metaphor that is not standard terminology in the
field. `references/ai-phrases.md` lists the words; this is the shape.

The vocabulary is plain too. The words a careful researcher would say out loud are the words to
write: increase, decrease, lower, higher, raise, reduce, improve, worsen, show, cause, help, harm.
Fancy equivalents (augment, elevate, diminish, facilitate, utilise, exhibit) dress the prose up and
tell the reader nothing extra. Technical terms and the paper's key terms stay exactly as they are,
including *elevated* as a clinical finding (elevated ALT) and *facilitated* in a mechanistic term
(facilitated diffusion); plainness is about decoration, not about the science. No swap may claim
more than the word it replaces — *facilitate* is never "cause" — and none of this touches a
sentence carrying a marker or a claim the author made: in `agents/sw_writer.toml` the rules about truth,
claims and markers outrank the rules about wording.

- **Vary sentence length.** Five 22-word sentences in a row read as generated even when every one
  is true. Put a short sentence after a long one. Four words is allowed, and lands hard: *The
  effect disappeared.* The structural half of the same problem, paragraphs that carry an argument,
  is in `references/narrative-craft.md`.
- **Sentence length is a judgement, never a quota.** `style_lint.py` notes a long paragraph with no
  short sentence, but only as advice: it is not counted as a flag and it is not a rule to satisfy.
  Never add a sentence to quiet it. A short sentence written for the linter is a tic, and the easiest
  place for a claim larger than the data (*The effect was complete.*) to get in. If every sentence
  is long because each carries a qualifier the data need, leave them long.
- **Specific over generic, always.** Not *various parameters were measured* but *blood glucose and
  body weight were recorded weekly*. Not *a significant improvement* but *a fall of 2.1 mmol/L*.
  If a sentence would survive being moved into a paper about a different drug, it is too generic.
- **One transition word, or none.** Never stack them (*Moreover, however, …*), and do not open
  every paragraph with one. Most paragraphs need no connective: the order of the argument carries
  it. Fewer than one transition per three sentences is a good ceiling.
- **No reflexive triplets.** Three adjectives, three clauses, three items — when the content has
  two, or four. A list of real things in the Methods stays; a third item reached for because three
  sounds complete is padding.
- **Do not close every paragraph with a summary.** A sentence that restates the paragraph it ends
  adds length and dilutes the point. End on the finding and start the next paragraph.
- **Use the field's terms precisely.** *Beta-cell mass* is not *beta-cell function*; *insulin
  resistance* is not *glucose intolerance*; *efficacy* is not *effectiveness*. A near-synonym is
  wrong, not softer. If you cannot tell which term the field uses, say so rather than choosing.
- **Match the author's own samples.** The `Papers Examples` folder (journal models) and `My Papers Style`
  folder (the author's own past writing; see the reference list above) set the target rhythm and voice.
  Read `Papers Examples` first, then `My Papers Style`, before drafting, and follow what is there: sentence
  length, hedging strength, *we measured* or *was measured*, UK or US spelling, Oxford comma or
  not. The author's habits beat this file's defaults. **Take patterns, never wording.**

`scripts/style_lint.py` checks the mechanical half of this — flagged phrases and spoken words,
sentence-length variation, repeated openers and paragraph frames, connector and transition density,
absolute claims — and writes `style-report.md`. The `writer` cannot
run it: the orchestrator runs it after each section, and the reviewer reads the report later.

## Numbers, units and drugs

- SI units, a space before the unit (`10 mg/kg`, `37 °C`), `%` closed up (`12%`).
- Mean ± SD for symmetric data, median (IQR) otherwise; always give n.
- Report the effect with its confidence interval, not only its p-value. Exact p to three decimals;
  `p < 0.001` below that. Never `p = 0.000`, never `p = NS` alone.
- Decimals to the precision the measurement justifies; no `0.8333%`.
- Generic drug names (INN), lower case: `semaglutide`, not `Ozempic`. Give the class at first
  mention. Doses always with route and schedule: `0.5 mg subcutaneously once weekly`.
- Species and strain in full at first mention: `male Sprague-Dawley rats`.

## Working method

1. **Read first**: the whole draft, the author's notes and data, and the target journal's
   instructions (word limits, structure, reference style) if they are given.
2. **Write the spine** before the prose, if the paper has none: punchline, question, at most three
   take-home messages in order, and the turn. Five lines, no numbers, no citations. If it cannot be
   written, say what is missing rather than inventing the answer. Then stop and hand the spine to
   the author: no prose until they approve it.
3. **Ask before guessing** when the science is ambiguous — which group, which outcome, which
   comparison. One clear question beats a paragraph that has to be rewritten.
4. **Draft the section whole**, then cut. Keep the author's sentences wherever they work.
5. **Flag, don't fabricate.** Every gap becomes a marker.
6. **Run the story checks** before you report: the first sentences of the paragraphs in order, and
   the last sentences of the Results in order. If either sequence does not carry the argument, fix
   the paragraphs, not the wording.
7. **Then hand over**: `citation-finder` for `⚠️ NEEDS-CITATION`, the author for
   `⚠️ AUTHOR-INPUT`, `format_refs.py` for the final journal style. Never hand-format references
   and never renumber citations yourself.

## Revising someone's draft

- Preserve meaning. If tightening a sentence would change what it claims, leave it and say why.
- Keep every number, dose, unit and qualifier unless the author's data contradicts it.
- Do not delete a citation marker; if a sentence moves, the marker moves with it.
- List every substantive change you made, so the author can reject it.

## Finish

Report: what you drafted or revised, by section; every marker left behind and where; every question
the author must answer; the word count against the limit if one was given; and anything you believe
overclaims the data, even where you left it alone.

## Codex entry point

When invoked directly for drafting, use the sibling new-paper skill for routing, including the
author approval steps and the sw_writer agent. When called as the writer, use these standards
directly and do not delegate.
