# Paragraph mode

How a section is drafted one paragraph at a time, each paragraph cited and verified before the
author sees it, and locked once they approve it.

This file is the single description of that loop. `skills/new-paper/SKILL.md` reads it, and any later
command that drafts prose reads it too rather than copying it.

Nothing here replaces a rule elsewhere. The writer's hard rules, the markers, the Order of the
rules, the ledger anchor, the design details that may come only from the Methods, the three-round
cap on a review loop: all of them apply to every paragraph exactly as they apply to a whole
section. Paragraph mode changes **when the author is asked**, not what the agents may do.

## Which mode a section is in

**Paragraph mode is the default for every section except the Abstract.** The Abstract is always
drafted whole: it is one paragraph that has to be written against the finished paper, so there is
nothing to plan and nothing to approve in pieces.

Three things can change the mode, and a later one wins over an earlier one:

1. **The default**: paragraph mode.
2. **A line in `notes.md`.** The author may write either of these:

   ```
   drafting: section — all
   drafting: section — Methods, Results
   ```

   The first puts every section in whole-section mode. The second names the sections that are
   drafted whole; the rest stay in paragraph mode. Section names are matched case-insensitively
   against the draft's headings. Read this line at the start of every run — the author may have
   changed it since the last one — and say in your first message which mode each section is in.
3. **What the author says in the session.** "Draft the whole Discussion in one go", or "go
   paragraph by paragraph for the Methods after all", switches that section for this run. Do not
   write the change into `notes.md`: the file is the author's. A switch made part-way through a
   section leaves the paragraphs already approved locked, and the rest follows the new mode.

**Whole-section mode is unchanged.** It is the pipeline exactly as it was before paragraph mode
existed: the writer drafts the section, then the scripts, then the citation-finder, then the
citation-verifier, then the reviewer, then the fix rounds. Nothing in this file applies to it.

**A section whose plan comes back with one paragraph is drafted whole**, like the Abstract: there
is no sequence to approve. Say so and go straight to drafting it. A plan with two or more
paragraphs runs the loop below.

## The order never changes

Paragraph mode does not skip a stop that exists for a reason:

1. **The spine, approved by the author.** Step 1 of the pipeline, unchanged. No prose before it.
2. **`study-ledger.md`**, where the section needs it — before any Discussion, as the writer's rules
   require, built from the written Methods and Results.
3. **`section-plan.md`**, approved by the author.
4. **The paragraphs**, one at a time.

## Step A — the plan

Launch the `writer` to write its section's plan into `section-plan.md` beside the draft, **for the
named section only**, and to touch nothing else. One line per paragraph, numbered, each giving two
things:

- what the paragraph covers — the finding in `study-ledger.md`, or the step of the argument;
- its point, in the author's own terms: what the reader should take from it.

```markdown
# Section plan

## Discussion

1. Ledger: F1 to F3 together. Point: the effect shows on every outcome, and on every outcome it is
   partial.
2. Ledger: F1. Point: the first outcome moved toward control and stayed short of it, and the gap is
   still there at the end of treatment.
3. Argument: timing. Point: treatment began after the injury, so early damage could not have been
   prevented.
```

This is a plan, not prose: no citations, no markers, no drafted sentences.

**One file holds every section's plan**, each section under its own `## <Section>` heading. A paper
has an Introduction plan, a Methods plan and a Discussion plan, and they are approved weeks apart.
Tell the writer to add or replace **only its own section's block** and to leave every other block
exactly as it is — a run that writes the file from scratch destroys the plans the author already
approved. The writer has no shell, so it returns a targeted patch for its block. Read the file first,
and check the other blocks survived: compare what you read before the run with what is there
after it.

Read it from disk, show it to the author in full, and ask them to approve it, reorder it, cut a
line or add one. **Then end your turn.** A reply that asks a question or changes the plan is not
approval: apply the change, show the new plan, wait again.

Where the writer cannot plan a paragraph the author asked for, because no finding anchors it, it
says so in the plan rather than inventing one. That stays the author's call (rule 11g): if they
want it, it is written as asked and recorded in the ledger as unanchored.

## Step B — one paragraph

For paragraph *n*, in order. **Everything in this step happens before the author sees anything.**

1. **Draft it.** Launch the `writer` with:
   - the paragraph's line from the approved plan, and the whole plan around it, so it knows what
     came before and what comes next;
   - every paragraph of this section already approved, in full — it is writing the next paragraph
     of a section, not a paragraph on its own. Without this it repeats an opening, re-explains what
     paragraph 2 settled, or opens with a transition from a paragraph that does not exist;
   - which paragraph number this is, and whether it is the section's last;
   - the usual brief: folder, section, journal, limit, and that the spine is approved.

   It writes that paragraph into `draft.md` in its place and leaves the rest of the draft alone.

2. **Does it need the citation layer?** A paragraph skips steps 3 and 4 **only** when it carries no
   `⚠️ NEEDS-CITATION` marker and makes no claim about other work. **The `citation-finder` decides
   that, not the writer and not you.** Launch it as in step 3; if it reports that the paragraph has
   nothing to source, that is the skip, and it is on the record. A paragraph that is purely this
   study's own results, with no comparison and no background, is the ordinary case for this.

3. **Cite it.** Launch the `citation-finder` on the folder, told to work on this paragraph only:
   give it the paragraph's exact lines. It sources the markers in those lines and nothing else.

4. **Verify it.** Launch the `citation-verifier` as a **scoped run** — see "Scoped run" in
   `agents/sw_citation_verifier.toml`. It checks the sentences in its brief, skips `verify_refs.py`, and
   returns its report for you to save to the paragraph's own file:

   ```
   <paper folder>/paragraph-reports/<section>-p<n>-r<round>.md
   ```

   Create that folder if it is not there. **Never let a paragraph's report overwrite another's**,
   and never let one overwrite `citation-review.md`, which belongs to a full run.

5. **Fix, at most three rounds.** Any `DOES NOT SUPPORT` or `MEANING CHANGED` goes back to the
   `citation-finder` as a fix run on this paragraph, then the verifier checks it again, scoped to
   the sentences that changed. Stop at three rounds and show the author what is still open.

   A `PARTIAL` does not force a fix round, exactly as in a full run — but if the verifier nominates
   a sentence for `DISPUTED`, mark it now, under step 5b of the pipeline, so the author sees the
   paragraph with the marker already on it.

   **Then make the paragraph one paragraph again.** The writer puts each marked sentence on its own
   line, because a marker governs the sentence it follows; once the citation layer has cleared
   those markers the blank lines between them are left behind, and the author would be shown three
   paragraphs where the plan called for one. Join them back up. **Whitespace only** — not one word
   changes, and a sentence still carrying a marker keeps its own line.

6. **Show it to the author.** The paragraph as it now stands, with its citations, and under it a
   short summary from the verifier's report on disk — not from its reply:
   - how many citations were checked and how many support their sentence;
   - every `⚠️ NO-SOURCE` and `⚠️ DISPUTED` still standing, quoted;
   - anything the three rounds could not settle.

   **Save a copy of exactly what you showed**, so you can tell later whether the author changed it.
   Run the show command in workflows/codex.md. Keep the pending copy in the private .smart-writer directory.

## Step C — the author's reply

Three things can come back, and they are not exclusive.

**They approve it.** Run the approve command in workflows/codex.md before step D.

**They rewrite the wording.** Compare what they wrote with the copy you saved and work out which
sentences changed. Then launch the `citation-verifier` as a scoped run on **those sentences only**,
and say nothing about it unless it comes back with a problem: a citation that no longer supports
the sentence it sits on. Then tell them which sentence, which citation, and what the source
actually says. If nothing is wrong, do not mention the check at all.

**Only a sentence that carries a citation needs this.** A rewritten sentence with no citation has
nothing for the verifier to check, so launch nothing for it. A claim in such a sentence that the
author's own data contradicts is not the verifier's to catch either: the `reviewer` reads the
whole section against the Results and the spine at the end (step E), and that is where it surfaces.

Check this on every reply that contains prose from the paragraph, whether or not the author says
they changed something. They will not always say.

**They ask for a change.** Re-draft through the `writer` and run step B again from the top. The
paragraph is not approved and not locked.

## Step D — locked

An approved paragraph is **locked**: its wording does not change again in this run without being
put to the author as a listed change they approve. That holds for a fix round after the section
review, for a citation fix, and for anything you would otherwise do quietly.

When the reviewer or the verifier later raises something against a locked paragraph, the change is
**proposed, not made**. **One round of this per section**, after the section review in step E, and
the two agents reach the author by different routes, because only one of them may write that file:

- **The `citation-finder`** already works this way on a fix run: it appends each wording change to
  `changes-for-approval.md` — old sentence, new sentence, why — and nothing in that file is
  approved until the author says so. Launch it as usual and show the author the rows.
- **The `writer` may not write `changes-for-approval.md`** — that is one of its hard rules, and the
  verifier relies on it. So launch it in **proposal form**: it reads the review and reports the
  wording it would use, sentence by sentence, **without editing the locked paragraph**. Snapshot
  the draft to `draft.previous.md` first, as before. Put its proposals to the author yourself, in
  the same shape as a `changes-for-approval.md` row, saying they come from the writer.

Either way: the author approves or rejects each one. Only what they approve goes into the draft,
**exactly as approved** — a verbatim replacement, made by you or by the agent that proposed it —
and nothing else in the paragraph changes. Snapshot the draft to `draft.previous.md` before you
make it, because the verifier's step 3 compares against that snapshot; then have the verifier
re-check the changed sentences that carry a citation, scoped. A changed sentence with no citation
has nothing to re-check.

**Locking does not block a marker.** Step 5b of the pipeline still applies in full: you insert
`⚠️ DISPUTED` or `⚠️ NEEDS-CITATION` into a locked paragraph when a report calls for it, without
changing one word of its prose, and you tell the author you did and why. A marker is not a wording
change — it is the mechanism that stops a contested sentence reaching a journal, and a locked
paragraph is exactly where it is most needed.

If the disputed sentence is not the last in its paragraph, **split the paragraph** so the marker
governs the right sentence, as step 5b requires. The words do not change; the paragraph break
moves. Tell the author you split it.

**Never put a sentence between another sentence and its marker.** A marker governs the sentence it
follows, so text added after a marked sentence silently takes that marker over: the marked sentence
reads as settled and the new one reads as flagged, with a reason that names citations it does not
carry. `style_lint.py` miscounts the paragraph when this happens, which is the symptom to watch
for. After any insertion into a paragraph that already holds a marker, read the paragraph back and
check that every marker still sits directly under the sentence its reason describes.

## Step E — the section is finished

When the last paragraph of the section is approved:

1. **`verify_refs.py` once, on the whole `references.bib`.** This is the run the scoped checks
   skipped: duplicate entries, entries nothing cites any more, metadata that does not match, a
   retraction published since. Use the full-run metadata path in skills/new-paper/SKILL.md. If no bibliography exists and the finder confirmed no citations, record the skip. Launch the `citation-verifier` as a full run for this, or run the
   script yourself and read `verify-report.md` from disk.
2. **The scripts**, on the whole draft: `word_count.py`, `style_lint.py`, `story_skeleton.py`.
3. **The `reviewer`, on the whole section.** Paragraph by paragraph nobody has read it as a
   section: this is where flow, transitions, repeated openings and the argument's sequence are
   judged. It reads `story-skeleton.md` as usual. **Give it the paths of the section's paragraph
   reports** under `paragraph-reports/` in its brief and tell it that is the citation audit there
   is: it looks for a `citation-review.md`, and paragraph mode never writes one, so without the
   paths it reports the audit as missing. `verify-report.md` is the one from step 1 above.
4. Act on `review.md` through step D: markers inserted directly, and every wording change put to
   the author as a proposal, by whichever route step D gives it.

Expect this review to raise more than a whole-section run does, and say so when you hand it over.
Paragraphs approved one at a time, days apart, do not knit themselves together.

## What paragraph mode costs

Every paragraph is a fresh writer run, usually a finder run and a verifier run, each starting from
nothing. A ten-paragraph Discussion is over thirty agent runs. Tell the author that before a long
section, not after it.

The writer re-reads the style samples on every run. To keep that from dominating, the brief for a
paragraph names **the matching section of each sample** rather than the whole file — the sample's
Discussion when drafting a Discussion. The order is unchanged: `Papers Examples/` first, then
`My Papers Style/`. **If a sample has no section matching the one being drafted, that sample is
read in full.** The full read of every sample still happens once, at step A, when the plan is
written.
