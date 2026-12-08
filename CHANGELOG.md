# Changelog

Every released version, newest first. Each one is a git tag (`v0.1.0` and so on) and a
[GitHub release](https://github.com/MoSalah-Dr/smart-writer/releases).

Version numbers are `MAJOR.MINOR.PATCH`. A MINOR release adds a capability; a PATCH release fixes
behaviour without adding one. Nothing here has reached 1.0, so the markers and the pipeline's
shape may still change.

## Ideas for 0.2.3 (not built yet)

Each of these came out of the live tests of 0.2.0 and 0.2.2. Nothing below is in the plugin yet.

- **Spine update and re-approval after a fix round.** In the 0.2.2 test the fix round correctly
  removed three claims the data do not carry (a dose-response, an equivalence with the positive
  control, and a pairing of two outcomes measured in different animals), but `story-spine.md` still
  stated all three. An abstract drafted from that spine would bring every one of them back. After a
  fix round that changes what the draft claims, the orchestrator should revise the spine to match,
  name what changed, and stop for the author's approval again before an abstract or title is drafted.
- **Stale `DISPUTED` markers brought to the author.** A fix round can satisfy a dispute by rewording
  the sentence beneath it. The marker then objects to text that is no longer there, and only the
  author may clear it. In the 0.2.2 test four of six were stale. At hand-back the orchestrator should
  list each `DISPUTED` with its status (still stands, satisfied and clearable, or reason needs
  rewording) as a decision for the author, and never clear one itself.
- **Absolute-claim check.** A claim made absolute when the data are conditional: in the 0.2.2 test
  "at both doses" described an effect of the lower dose that was seen at one of three time points.
  The check would look for "both", "all", "every", "consistently" and similar quantifiers in Results
  and Discussion sentences and ask whether the numbers carry them. It can only point at a sentence;
  a human judges it.
- **Repeated "further studies are needed" endings.** Two or more Discussion paragraphs, or the
  conclusion and a paragraph before it, ending on "further studies are needed", "warrants further
  investigation" or a close variant. It is a formula in the same family as the repeated
  "We next asked whether" frame, and the ending says nothing about which study would settle what.

## 0.2.2 — the spine is a hard stop

**`/new-paper` now stops at the spine and waits.** Every run shows `story-spine.md` and drafts
nothing until the author approves it, with no exceptions: not for a short section, not when the
spine looks obviously right, and not when the author asked for the whole pipeline in one go. In
0.2.0 and 0.2.1 the writer wrote the spine and carried straight on into the prose, which is the
one thing the spine exists to prevent. Step 1 is now the spine and the stop; drafting is step 1b.

**Results paragraphs set up what they answer; they do not have to ask a question.** The rule used
to read "a paragraph asks one question and answers it in its last sentence", which forced a literal
question onto paragraphs that do not need one, including the first paragraph of the section, whose
job is to describe the approach. A later paragraph now opens with a sentence that sets up what the
paragraph answers — often what the previous result left open — and a literal question is used only
where it reads naturally. The answer still goes in the last sentence.

**New lint: the formula opener.** Two or more paragraphs in one section opening with
"We next asked whether", "Next, we examined whether" or a close variant are flagged. A repeated
frame is one of the plainest tells of machine-written prose, and it is what a question-first rule
produces when followed mechanically.

**Hook fixes, both of which hid real problems:**

- The hook treated a plugin's own source files as manuscripts, because an agent or skill that
  explains the markers contains the words it looks for. It wrote `style-report.md` into
  `agents/` and `skills/` in this repository. It now walks up for `.claude-plugin` and skips any
  plugin's source tree, installed or not.
- The guard for the plugin's own folder compared strings, so a paper folder whose name merely
  started with the plugin folder's name — `smart-writer-tests` beside `smart-writer` — counted as
  the plugin's own files, and its drafts were silently never linted. Paths are now compared as
  paths.

## 0.2.1 — notes the author wrote to themselves

Unmarked administrative text is a submission defect that no marker count catches, and 0.2.0's
check missed instructions addressed to a person, such as "Check with the lab whether the second
cohort used the same batch before we submit."

Now flagged:

- a sentence that opens with an instruction: check, ask, confirm, verify, double-check, find out,
  remind, chase, send, email, look up;
- asking or checking with the lab, team, PI or colleagues, not only the author, statistician or
  supervisor;
- "before we submit" and its variants.

Now passes, having been flagged by mistake: "needs to be confirmed in a larger cohort", "remains to
be confirmed by an independent laboratory". Bare "to be confirmed", and "confirmed by the author",
are still flagged.

Tested on 35 sentences: 17 that must be flagged, including everything 0.2.0 caught, and 18 that
must pass — among them "remains unclear", "it is unclear whether", "remains unknown",
"Check-point inhibitors", "We checked whether" and "Asked about".

## 0.2.0 — the writing layer

The story half of the writing skill, on top of 0.1.0's citation layer.

- **A five-line story spine before any prose.** `story-spine.md` holds the punchline in words, the
  question the reader came for, at most three take-home messages in the order they will be told,
  and the turn.
- **`references/narrative-craft.md`**: the story structure the writer works to, with the source of
  each rule and worked before/after examples for every section. Every example is invented.
- **`story_skeleton.py`**: prints the first and last sentence of every paragraph, so the
  topic-sentence test and the answer test can be run without rereading the draft.
- **The answer-in-the-last-sentence rule is scoped to the Results.** Discussion paragraphs lead
  with their claim.
- **The "no short sentence" lint is advisory only**: in its own section, never counted as a flag,
  never in the exit code, never mentioned by the hook.
- **The reviewer checks the spine against the data**, so a result is never bent to fit the story.

Fixes: writing the spine no longer overwrites the draft's `style-report.md`, and the Stop hook no
longer counts markers in the skeleton instead of the draft. The linter moves an inline
`AUTHOR-INPUT` or `DISPUTED` note to the end of its line, as `word_count.py` does.

## 0.1.0 — the citation layer

First release.

- **No reference metadata is ever written from memory.** Entries are fetched from PubMed and
  Crossref by `fetch_bib.py`; `verify_refs.py` checks that each reference exists, that its metadata
  agrees and that it is not retracted.
- **The agent that finds a problem is never the agent that can paper over it.**
  `citation-verifier` reads each cited source and judges whether it supports the exact sentence
  citing it; `reviewer` audits the manuscript as a strict Q1 reviewer. Neither has a Write or Edit
  tool.
- **Four markers carry unfinished work to the author**, and no agent can clear the last three:
  `NEEDS-CITATION`, `NO-SOURCE`, `AUTHOR-INPUT`, `DISPUTED`.
- The `academic-writing` and `citations` skills, the `/new-paper` pipeline command, `word_count.py`,
  `style_lint.py`, and `format_refs.py` with a Vancouver CSL.

## Installing a particular version

`claude plugin install` and `claude plugin update` take no version argument: an update moves to the
latest version the marketplace offers. To use an older one, point the marketplace at that tag.
Because this repository is its own marketplace (`"source": "./"`), the tag fixes the plugin's code
as well as the catalog.

A marketplace name can only be registered once, so the current one has to go first. Removing it
uninstalls its plugins; nothing in a paper folder is touched.

```
claude plugin marketplace remove smart-writer
claude plugin install smart-writer --marketplace MoSalah-Dr/smart-writer#v0.2.1
```

Back to the latest:

```
claude plugin marketplace remove smart-writer
claude plugin install smart-writer --marketplace MoSalah-Dr/smart-writer
```

A tag is a fixed commit, so a pinned install stays where it is. A marketplace added at a branch
follows that branch's latest commit instead. Restart Claude Code after either command: a running
session keeps the plugin it started with.
