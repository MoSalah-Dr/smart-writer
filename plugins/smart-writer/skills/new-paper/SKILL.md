---
name: new-paper
description: Set up a paper folder and run the full pipeline on it — writer, then citations, then verification, then review — reading every report from disk and stopping after three rounds.
---

## In-text citation format

For manuscript prose in chat, Markdown, previews and Word, place each complete in-text
citation in bold immediately before the sentence's final punctuation. Keep the final
punctuation outside bold, with no intervening space. Use `Claim **[@Key]**.` or
`Claim **[@A; @B]**.` in Pandoc Markdown. In readable author–year text show the
verified citation as **(Author et al., Year)**. Include all parentheses, numbers and
separators in bold. Avoid narrative citations. Split claims with different sources into
separate sentences so each citation supports its own claim. Preserve existing keys and
approval locks. Do not apply this formatting to bibliography entries or audit logs.


## Explicit unattended review requests

For an explicitly automatic narrative literature review using supplied PubMed identifiers or an
authorized public search query, follow the sibling auto-review skill instead of the interactive
steps below. The user's choice of automatic mode replaces the spine and paragraph pauses for
that run only. Never infer permission to publish, invent evidence, bypass checks or overwrite
a manuscript. All other runs use the interactive workflow below.

You are the **orchestrator** for the smart-writer pipeline. You do not write the paper, find the
citations or review the draft: four agents do that, and you run them in order, run the scripts they
cannot run, and decide what goes back to the author.

Use the paper folder, optional section, journal and word limit from the user request. If no folder was given, ask for one and stop.

## Codex execution contract

Resolve <ROOT> as the absolute directory two levels above the directory containing this SKILL.md.
Replace it in command examples and task briefs. Use the author’s paper as the working directory.
Read `<ROOT>/workflows/codex.md` before dispatch. Use Codex custom agents through spawn_agent
by exact agent_type. Wait for report validation before closing each child. The following short names
throughout this plugin refer to these roles.

| Task | agent_type |
|---|---|
| writer | sw_writer |
| citation-finder | sw_citation_finder |
| citation-verifier | sw_citation_verifier |
| reviewer | sw_reviewer |
| abbreviation-checker (on request) | sw_abbreviation_checker |

On an explicit single-stage request, perform that stage only with its role and prerequisites.
Use the full workflow for new-paper requests. Never substitute one role for another.
If roles are missing, tell the author to run install.py from the checkout and restart Codex.
Never simulate a completed agent run.

## The rule that matters most

Read every report from disk at every decision point. A summary is insufficient.
For read-only roles save the complete returned report verbatim first. If the report is
incomplete, request the missing parts. Never use a stale report from a previous run.

The files are `verify-report.md`, `citation-review.md`, `changes-for-approval.md`,
`style-report.md` and `review.md`, all beside the draft. The writer also writes `story-spine.md`
(the paper's punchline, question, take-home messages in order, and the turn) and you write
`story-skeleton.md`, both beside the draft.

## How a section is drafted

**Every section except the Abstract is drafted one paragraph at a time by default**, each paragraph
cited and verified before the author sees it, and locked once they approve it.

Read `<ROOT>/workflows/paragraph-mode.md` before you draft anything. It holds that
loop in full: how the mode is chosen, how the author switches it, the plan, the per-paragraph
sequence, what locking means, and what happens at the end of a section. It is one file so that a
later command can use the same loop without a copy of it drifting out of step.

**Whole-section drafting is unchanged and still available.** A `drafting: section — all` line in
`notes.md`, a list of section names on that line, or a word from the author in the session puts a
section back on the path in steps 1b to 6 below, exactly as it was. The Abstract is always drafted
whole.

Steps 1b to 6 describe the whole-section path. In paragraph mode they still happen — the same
agents, the same reports, the same three-round cap — but per paragraph and in the order
`paragraph-mode.md` sets out, with the author approving each paragraph on the way.

## Step 0 — the folder

Follow the init and mode commands in workflows/codex.md. Check these postconditions:

- If there is no draft, create `draft.md` with a `title` front-matter line and empty `# Introduction`,
  `# Methods`, `# Results`, `# Discussion` and `# References` headings.
- If there is no `notes.md`, create it and tell the author to put their rough notes and data there:
  the writer works from it and will invent nothing that is not in it.
- **Never overwrite an existing file.** If a draft is already there, work on it.

Ask the author, once, for anything the run needs and nothing more: which section to draft, the
target journal, and its word limit. Then stop asking and work.

Read `notes.md` for a `drafting: section — …` line, every run: it may have changed since the last
one. Say in your first message which mode each section you are about to draft is in, and that a
word from the author switches it either way.

## Step 1 — the spine, then stop

**Every run stops at the spine and waits for the author's approval before any prose is drafted. No
exceptions:** not for a short section, not when the spine looks obviously right, and not when the
author asked for the whole pipeline in one go.

- **No `story-spine.md` in the folder:** launch the `writer` for the spine and nothing else. Say in
  so many words that this run writes `story-spine.md` only and must not touch `draft.md`. Five
  lines: the punchline in words, the question the reader came for, at most three take-home messages
  in the order they will be told, and the turn. If the notes cannot supply the spine, the writer
  says what is missing; that is a question for the author, not something to invent.
- **A `story-spine.md` already there:** do not assume it still stands.

Either way, read `story-spine.md` from disk, show it to the author in full, and ask them to approve
it or change it. **Then end your turn.** Launch nothing else, run no script, and draft nothing. A
reply that asks a question, changes the spine or approves something else is not approval of the
spine: apply the change (the writer edits `story-spine.md`, or the author does), show the new
version and wait again. Rewriting five lines is cheap; rewriting an Introduction is not.

Only when the author has said the spine is approved, go on — to `paragraph-mode.md` for a section
in paragraph mode, or to step 1b for one being drafted whole — and tell the writer the spine is
approved.

If a later round changes the spine (a result did not fit it, or the reviewer raised a MAJOR against
it), stop the same way and get the new spine approved before the next prose round.

## Step 1b — writer

In paragraph mode this is step B of `paragraph-mode.md`, with the paragraph's brief added; the
rules below hold either way.

Launch the `writer` agent with the folder, the section, the journal and the limit, and tell it the
author has approved `story-spine.md`. It has no shell, so it cannot run anything: you run the
scripts. When web tools are available it may search. Otherwise supply public sources in the brief or retain unresolved markers. Every fact taken from the web arrives inside
`⚠️ NEEDS-CITATION: PMID <id>` (or DOI, or URL), with every page it read logged in
`sources-seen.md`. Those ids are suggestions for the citation layer, not citations. Tell it which of
these it is:

- a first draft of a section, from `notes.md`; or
- a fix round, acting on `review.md`.

A **Discussion requires written Results**. If Methods are missing, use only author data or notes for design details and flag remaining gaps under writer rule 11. When both sections are present, the writer reads them and
`notes.md`, writes `study-ledger.md` beside the draft before any prose, and **stops and asks if the
Results are missing**. Pass its question to the author and wait; never ask it to draft a Discussion
from the spine and the notes alone. If the Methods and Results sit in a different file from the
Discussion, tell it where. **Pass the author's instructions about structure to the writer exactly as
they gave them**: the author's brief wins on structure, so a paragraph they ask for that has no
finding to anchor it is written as asked and recorded in the ledger as unanchored (rule 11g).

Before a fix round, **snapshot the draft** to `draft.previous.md` so the reviewer can compare
versions. Do not edit that snapshot afterwards.

## Step 2 — the scripts

You run these; the writer cannot. All three live in the plugin. Omit --limit when no limit was supplied. Exit code 1 for a word limit or style flag is a finding. Continue to the next script and review all findings.

```
python "<ROOT>/skills/academic-writing/scripts/word_count.py" "<folder>/draft.md" --limit <n>
python "<ROOT>/skills/academic-writing/scripts/style_lint.py" "<folder>/draft.md"
python "<ROOT>/skills/academic-writing/scripts/story_skeleton.py" "<folder>/draft.md" --out "<folder>/story-skeleton.md"
```

Quote the paths: they contain spaces. `style_lint.py` writes `style-report.md`. Run it after every
section, and pass the numbers back to the writer when it needs them. It also flags a narrative
defect, a paragraph that closes by restating its opening, and notes a long paragraph with no short
sentence. That second one is advisory: it is not counted as a flag, and it is never a reason for a
fix round.

`story_skeleton.py` writes `story-skeleton.md`: the first and last sentence of every paragraph, with
the middle removed. Read the first sentences in order, then the Results closing sentences in order.
If either sequence does not carry the argument, that is a writer fix, not a wording fix, and it is
worth one of the three rounds. Read Discussion paragraphs by their first sentences only: they lead
with their claim, so their last sentences are not meant to carry the argument.

## Step 3 — citation-finder

Launch it on the folder. It sources every `⚠️ NEEDS-CITATION` marker the writer left, creates each
BibTeX entry with `fetch_bib.py`, logs each citation in `citation-log.md`, and removes the markers
it resolves. It never writes metadata by hand.

Leave `⚠️ NO-SOURCE` and `⚠️ AUTHOR-INPUT` markers alone — they are not its work.

## Step 4 — citation-verifier

For a full run, execute `python "<ROOT>/sw.py" verify "<folder>"` before dispatch.
If there are no citations and no bibliography, record that fact and skip metadata verification. If citations exist without the file, return the missing keys to the finder. A metadata exit code 1 requires reading the failures. If the command failed to generate a report, do not use a previous one. Launch the independent verifier to read each cited source. Save its complete
`citation-review.md` according to the Codex handoff rules.

In paragraph mode this is its **scoped run**: the sentences of one paragraph, no `verify_refs.py`,
and a report of its own under `paragraph-reports/`, so no paragraph's report overwrites another's.
`verify_refs.py` runs once on the whole `references.bib` at the end of the section, as a full run.

On a full run read the newly produced `verify-report.md` and `citation-review.md` from disk. For a scoped run read only the new paragraph report. Keep UNCHECKED evidence open and tell the author what is missing. Any `FAIL`, `DOES NOT SUPPORT` or
`MEANING CHANGED` goes back to the `citation-finder` as a fix run, and `changes-for-approval.md`
holds any wording it changed — **nothing in that file is approved until the author says so.**

## Step 5 — reviewer

Launch it on the folder. It reads the draft, `notes.md`, the snapshot, every report and, for a
Discussion, `study-ledger.md`, which it checks against the Methods and Results before it checks
the Discussion against the ledger. Save its returned `review.md` with MAJOR and MINOR issues.

Read `review.md` from disk.

### Step 5b — mark the disputed sentences yourself

The reviewer and the verifier are read-only by design, so neither can mark the sentences it
objects to. **You do that, after every review round.**

For every sentence that `review.md` or `citation-review.md` reports as contradicted by evidence, or
as carrying a claim its own cited sources do not support, insert a marker on the line after it:

```
⚠️ DISPUTED: <one line — what disagrees with it, and who found that>
```

Change no wording. The marker goes immediately after the sentence it concerns, because a marker
governs the sentence it follows — so if the disputed sentence is not the last in its paragraph,
split the paragraph rather than letting the marker land on the wrong sentence.

This exists because of a real hole. The 18 marked gaps in a draft are safe: markers pass into the
formatted output as literal text, so they cannot be submitted by accident. A contested sentence
recorded **only** in `review.md` has no such protection — it reads as finished prose and goes to the
journal. Marking it puts it under the one mechanism that cannot be missed.

**Only the author clears a `⚠️ DISPUTED`.** Never remove one, never ask the writer to, and never
accept a fix round that made one look stale by rewording the sentence beneath it.

**A locked paragraph is marked like any other.** An approved paragraph's wording is settled, but
this step is not a wording change: insert the marker, split the paragraph if the sentence is not
the last one, change nothing else, and tell the author you did it and why.

## Step 6 — the loop, three rounds at most

Writer fixes, reviewer re-reviews. Two rounds is usually enough; stop at three.

Before each fix round, work out **which issues are actually the writer's**. Most MAJORs in a real
review are not:

- A `⚠️ AUTHOR-INPUT` marker needs the author. The writer must not resolve one, and you must not
  either.
- A `⚠️ NO-SOURCE` sentence is the author's decision, not a defect to edit away.
- A statistical choice, a missing protocol, an approval number, a mortality count: the author.
- A metadata or support failure: the citation layer, not the writer.

Give the writer only what it can fix, and say plainly which items you are holding back and why.

**Never let the loop run until nothing is flagged.** A paper rewritten until the linter is silent is
usually worse than it started. Check after every round that the prose still says what the author
meant: that no dose, route, timing or number has gone, that no sentence has been narrowed until it
is trivially true, and that every `⚠️ NO-SOURCE` sentence is still there.

## Step 7 — hand back

Report to the author:

1. What each agent did, and what each report says — quoting from the files, not from the replies.
2. Every unresolved marker, grouped by what it needs from them.
3. Every row of `changes-for-approval.md`, awaiting their approval.
4. What is still open after the last round, and why it could not be settled in the loop.
5. The word count against the limit, and the style flags you judged worth acting on.
6. In paragraph mode: which paragraphs are locked, and where the per-paragraph reports are.

Then stop. Do not start another round, do not resolve an author decision, and do not format the
references — use the Word export procedure in `workflows/codex.md` when asked.
