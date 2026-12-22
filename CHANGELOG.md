# Changelog

Every released version, newest first. Each one is a git tag (`v0.1.0` and so on) and a
[GitHub release](https://github.com/MoSalah-Dr/smart-writer/releases).

Version numbers are `MAJOR.MINOR.PATCH`. A MINOR release adds a capability; a PATCH release fixes
behaviour without adding one. Nothing here has reached 1.0, so the markers and the pipeline's
shape may still change.

## Ideas for a later version (not built yet)

Each of these came out of the live tests of 0.2.0 and 0.2.2. Nothing below is in the plugin yet.
The repeated-endings idea that was listed here is built in 0.2.3, and so is the literature half of
the absolute-claim check; the half about the author's own data is still open.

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
- **Absolute claims about the author's own data.** 0.2.3 checks absolutes about the literature
  ("the only study", "the largest trial"). It does not see a claim made absolute when the author's
  own data are conditional: in the 0.2.2 test "at both doses" described an effect of the lower dose
  that was seen at one of three time points, and "All treated groups differed from vehicle" passes
  too. The check would look for "both", "all", "every", "consistently" and similar quantifiers in
  Results and Discussion sentences and ask whether the numbers carry them. It can only point at a
  sentence; a human judges it.

## 0.7.1 — a title with a subtitle no longer fails the metadata check

`verify_refs.py` compared an entry's title with Crossref's `title` field alone. Crossref sometimes
keeps a subtitle in a separate `subtitle` field, so a correct entry whose title has one, and which
matches PubMed letter for letter, scored about 0.5 against Crossref and was reported as a FAIL.
Fetching it again writes the same entry, and shortening the title would make it wrong against
PubMed, so a fix round could not clear it and could spend all three of its rounds trying. It showed
up in the Discussion test of 0.7.0, where a correct reference failed the section-end check.

- When Crossref has a subtitle, the check now compares the entry with both spellings of the title,
  the main title alone and "title: subtitle", and uses the better score. PubMed is compared as before.
- Tested on the paper that exposed it: the full-title entry now passes; the same entry with a wrong
  title still fails against both sources; an entry carrying only the main title still fails against
  PubMed, which spells out the full title, as it should. Both real bibliographies from the 0.7.0
  tests then pass in full, 12 entries and 8, with no FAIL and no WARN.
- Not changed: `fetch_bib.py` reads Crossref's title the same way when PubMed has no record of the
  paper, so for a paper that exists only on Crossref the entry it writes can lack its subtitle. That
  no longer causes a FAIL and it was not touched here.

## 0.7.0 — a section is drafted a paragraph at a time

**This changes what `/new-paper` does by default.** Every section except the Abstract is now
drafted paragraph by paragraph, each paragraph cited and verified before the author sees it, and
locked once they approve it. Whole-section drafting is unchanged and still there: a
`drafting: section — all` line in `notes.md`, a list of section names on that line, or a word in
the session puts any section back on the old path. The README says this at the top.

The loop is one file, `workflows/paragraph-mode.md`, read by the command rather than copied into
it, so a later command that drafts prose uses the same description instead of a second one that
drifts.

How a section goes now:

- The spine stop and `study-ledger.md` come first, exactly as before. Paragraph mode skips neither.
- The `writer` writes `section-plan.md`: one numbered line per paragraph, what it covers and its
  point, no prose. The author approves, reorders, cuts or adds. A plan that comes back with one
  paragraph is drafted whole, like the Abstract.
- Then, per paragraph and **before the author sees anything**: the `writer` drafts it, the
  `citation-finder` sources it, the `citation-verifier` checks those sources against its sentences,
  and a problem goes back to the finder, up to three rounds. The paragraph arrives with its
  citations and a short summary of what the verifier found.
- A paragraph skips the citation steps only when it has no `NEEDS-CITATION` marker and claims
  nothing about other work — and the `citation-finder` is what establishes that, not the writer
  and not the orchestrator.
- The author may rewrite the wording. The verifier then re-checks the changed sentences only, and
  the author hears about it only if a citation no longer supports what its sentence now says.
- An approved paragraph is **locked**: its wording does not change again without being put to the
  author as a listed change they approve. Markers are not wording: `DISPUTED` and `NEEDS-CITATION`
  still go into a locked paragraph when a report calls for one, with the paragraph split if the
  sentence is not its last, and the author is told.
- When the section is done: `verify_refs.py` once over the whole `references.bib`, the scripts, and
  the `reviewer` on the section as a whole, which is where flow, transitions and repeated openings
  are judged for the first time.

Two supporting changes, both agreed before they were made:

- **The `citation-verifier` gains a scoped run.** Given particular sentences, it checks those and
  skips `verify_refs.py`, writing to its own file under `paragraph-reports/` so no paragraph's
  report overwrites another's or `citation-review.md`. Its full run is untouched, its tool list is
  untouched, and it still edits nothing. The metadata script still runs once per section.
- **The hook's not-a-draft list gains `section-plan.md` and the `paragraph-reports/` folder.** A
  plan quotes the ledger's findings and a scoped report quotes the paragraph it audits, so without
  this the linter would run over them and the Stop check would count their markers instead of the
  draft's. Nothing else in the script changed.

Nothing else moved in the paragraph-mode change itself: no hard rule, no marker, no agent's tool
list. The `writer` still may not write `changes-for-approval.md`, so its proposals against a locked
paragraph reach the author through the orchestrator; the `citation-finder`, which may write that
file, keeps using it.

**A separate fix, found while testing and made at the author's request: HTML entities in
`references.bib`.** Crossref returns a journal name with an ampersand as `&amp;`, and `fetch_bib.py`
copied it through unchanged, so the entry printed `Nutrition \&amp; Metabolism`. Nothing flagged it:
`verify_refs.py` compares the metadata and the metadata was right.

- `fetch_bib.py` now decodes HTML entities, and drops inline tags such as `<i>`, in every field it
  fetches, before it escapes anything for TeX. A bare `<` in text such as `p < 0.05` is left alone.
- `verify_refs.py` now gives a WARN to any entry that already carries an entity (`&amp;`, `&lt;`,
  `&#38;`) in a field other than `url`, and says how to fix it: remove the entry and fetch its DOI
  again, which gives the same key, so the draft's markers still resolve. A clean `\&` never matches.
- Tested on the paper that exposed it: the fixed script writes `Nutrition \& Metabolism`; the
  verifier flags the one old entry and passes the other seven; after the remove-and-refetch the key
  is unchanged, the entity is gone and the whole file passes. The cleaner was also run on
  edge cases (an escaped tag, a bare `<`, numeric and hexadecimal entities, empty input).

What this costs: a fresh writer run per paragraph, and usually a finder and a verifier run too, so
a ten-paragraph Discussion is over thirty agent runs. To keep the style samples from dominating,
the full read happens once when the plan is written, and a paragraph run reads **the matching
section** of each sample — `Papers Examples/` first, then `My Papers Style/`, the 0.5.0 order
unchanged — reading a sample in full when it has no section matching the one being drafted.

**Tested** on an invented animal study. The agents in the tests were general-purpose agents told to
follow the new specification, not the released `writer`, `citation-finder`, `citation-verifier` and
`reviewer`, because a session loads its agents at start and the installed plugin predates this
change; the tool restrictions of the real agents are therefore not exercised here.

- An Introduction taken all the way through in paragraph mode: the plan (the author cut a line from
  it), three paragraphs, one of them cited by the finder and audited by a scoped verifier run, the
  single metadata check over the whole `references.bib`, and the `reviewer` on the finished section.
- A Methods in paragraph mode, two paragraphs; the finder looked at the first and confirmed that
  nothing in it needed sourcing, and the second was written knowing the first.
- A Discussion in paragraph mode **to the end**: the ledger first, then the plan, then all eight
  paragraphs, six of them comparing with earlier studies and each cited and audited by a scoped
  verifier run (every design detail of each cited study checked against its own paper, and a
  finding stated "by its table" checked against that paper's tables, which in several cases
  contradicted its own abstract). Then the section-end steps: one metadata check over the whole
  bibliography, a fix run for what it found, and the `reviewer` on the whole section.
- That section review found what no paragraph audit could: the opening paragraph answered "yes, it
  protects" while a later one said the design cannot tell limiting an injury from speeding its
  recovery. One sentence was marked and the paragraph split after it, no word changed.
- Whole-section mode through the `notes.md` line, in both its forms (one section named, two named):
  the sections around the one drafted came out byte-identical.
- A paragraph rewritten by the author so that it overstated its source: the scoped verifier flagged
  all three clauses and said the source was right and the sentence was not.
- A sentence rewritten by the author so that it contradicted their own data, in a paragraph with no
  citation, was approved and locked. The verifier never saw it, and the section review caught it
  and named it the most serious problem. The marker went under it without one word changing, and
  the paragraph was split after it.
- A locked paragraph came through the review byte-identical, and the plan file took three sections'
  plans in turn without the earlier approved plans changing by a byte.

**What the tests changed, before release.**

- Once the citation layer has cleared the markers, the blank lines the writer leaves between
  marked sentences would show the author three paragraphs where the plan called for one. The
  orchestrator now joins them, whitespace only.
- Text added after a marked sentence takes that marker over, so the marked sentence reads as
  settled and the new one as flagged. That is now a stated rule, with the linter's miscount of the
  paragraph as the symptom to watch for.
- One plan file holds every section's plan, each under its own heading, so a run that rewrote it
  would destroy plans the author had approved weeks before. The writer adds its block with `Edit`,
  never `Write`.
- The verifier's instructions now warn that a PMID sent to the PMC full-text endpoint does not
  fail: it returns a whole article, a different paper, with HTTP 200. A run was caught one step from
  reading one as the source.
- The writer's proposal form is spelled out in `writer.md` (it edits nothing and may not write
  `changes-for-approval.md`); the verifier's scoped run creates its report folder; the reviewer is
  pointed at the paragraph reports, since paragraph mode never writes `citation-review.md`; and a
  rewritten sentence with no citation launches no verifier run.
- The finder's fix-run instructions said to write the new entry first and delete the wrong one
  afterwards. When the wrong entry is the same paper, which is what a leftover entity is, the script
  answers `ALREADY PRESENT` and writes nothing, so that order cannot work. The instructions now say:
  save a copy, remove it, fetch the same DOI again, restore the copy if the fetch fails. The fix run
  that tested it kept the key, left the draft untouched and cleared the warning.

**Not covered.** The Methods was run for two paragraphs and the Introduction for one section, so the
section-end steps were exercised on the Introduction and the Discussion. A switch of mode part-way
through a section, and a section whose plan comes back with one paragraph, are specified but were
not run. The Gemini edition is unchanged and does not have paragraph mode.

**Known.**

- The Stop hook counts unresolved markers whenever the session pauses, so in paragraph mode its note
  appears at every pause for the author's approval, not once at the end of the run.
- `verify_refs.py` compares an entry's title with Crossref's `title` field alone. Crossref
  sometimes keeps a subtitle in a separate `subtitle` field, so a correct entry whose title has a
  subtitle scores about 0.5 against it and is reported as a FAIL, although it matches PubMed
  exactly. Re-fetching writes the same entry and editing it would make it wrong, so a fix round
  cannot clear it. It is a long-standing defect, not new in this release, and it is not fixed here;
  until it is, read that one FAIL, "title mismatch vs Crossref", on a title with a subtitle as a
  false positive. `fetch_bib.py` reads Crossref's title the same way when PubMed has no record.
  **Fixed for `verify_refs.py` in 0.7.1.**

## 0.6.0 — an abbreviation checker

A new read-only agent, `abbreviation-checker`, checks a draft's abbreviations against the
academic-writing skill's rules and lists every one that breaks a rule, with where it is:

1. used before it is defined;
2. defined twice in the body (a definition in the abstract or in a legend does not count, since
   those stand alone);
3. defined and never used again;
4. opening a sentence, where the term belongs in full (the rule added in 0.5.1);
5. in the title;
6. used in the abstract without being expanded there.

It also counts the abbreviations in the body against the skill's ceiling of about ten. It never
guesses what an abbreviation stands for, and it has no Write or Edit tool, so the changes stay with
the author or the `writer`. It is not part of the `new-paper` pipeline: ask for it when you want it.

Tested: the agent's instructions, followed by a test agent on an invented draft with five planted
mistakes (one of each of rules 1 and 3 to 6). It found all five and flagged nothing that was
correct, including a recurring term written in full at the start of a sentence and a definition
that opens a sentence in full. One debatable case went unreported: an abbreviation used before its
definition and never used after it, which was flagged under rule 1 but not also under rule 3.

## 0.5.1 — no sentence opens with an abbreviation

The abbreviation rule in the academic-writing skill gains one exception. An abbreviation is still
defined at first use and then used on its own, but a sentence never opens with one: at the start of
a sentence the term is written in full (*Alanine aminotransferase rose…*, not *ALT rose…*).
Mid-sentence, the abbreviation alone is used, as before.

Tested: a test agent followed the skill to draft a Results paragraph from invented notes in which
three abbreviated terms each recurred, some at the start of a sentence. No sentence opened with an
abbreviation; the two that began with a recurring term wrote it in full, and every mid-sentence
use was the abbreviation alone.

## 0.5.0 — two style folders, read in order

The writer's style samples now live in exactly two folders under `~/Documents/Smart Writer/`, and
it reads them in a fixed order:

1. **`Papers Examples/`** — published papers by other authors, the journal models. Read first.
2. **`My Papers Style/`** — the author's own past writing. Read second.

Numbered 0.5.0 and not 0.4.1 because it changes where samples are read from: anything left in an
old `style-examples/` folder stops being read.

What changed:

- **The writer read too little.** Before, it read one file from each folder. It now reads every
  sample in each folder, or the first three alphabetically if a folder holds more. A paper kept as
  both a text file and a PDF counts once, and the text version is read.
- **`papers examples/` is now `Papers Examples/`.** The session-start hook renames an existing
  folder in place, files and all, and replaces the starter README it wrote earlier. A README the
  author edited is left alone.
- **`style-examples/` is no longer read at all.** Its fallback read only files named `model-…` or
  `mine-…`, so samples saved there under any other name were silently skipped, and the writer
  drafted with no samples. If that folder still holds anything but its README, the hook now says so
  at each session start, naming the two folders to move the files into.
- The plugin's own pointer folder is renamed to match, and `.gitignore` keeps both folders out of a
  commit whatever their capitals, plus the old names.

Tested: the hook on a copy of a real folder (renamed, README replaced, reminder shown), on an
edited README (kept), on a fresh machine (both folders created) and on an old folder holding only
its README (no reminder). The writer's new instructions, followed by a test agent on an invented
study with two journal models in `Papers Examples/` and an empty `My Papers Style/`: it checked the
paper folder, then read both models in full from `Papers Examples/`, then checked
`My Papers Style/` and reported it empty.
The installed 0.4.0 writer also reached the folders, which confirms they can be read from outside
the paper folder. The tester's notes on unclear wording (which folder "the personal folder" meant,
the sort order for "first three", what counts as a sample, and what to report when one folder is
empty) are fixed in the same release.

## 0.4.0 — a humanizer skill

Adds `skills/humanizer/`, a skill that rewrites stiff or AI-sounding text so it reads as a careful
person wrote it, without changing what it claims, and has the `writer` run it as its last drafting
step. Numbered 0.4.0 and not 0.3.1 because it adds a capability.

- **What it does.** It works through 26 patterns in six groups (staging instead of stating, rhythm
  by rule, inflation and borrowed authority, formatting by rule, leftovers from chat and drafting,
  writing for the wrong reader), most with a Before/After example, and fixes only what sounds off.
  Patterns marked *weak alone* need another problem in the same passage before it acts.
- **What it protects comes first.** Numbers, units, p-values, doses, drug and group names, citation
  keys, LaTeX, figure and table references, direct quotations, claims and their strength are never
  changed. Unlike its source, it never adds a fact, result, reference or interpretation that is not
  in the original, because a scientific text must stay traceable to its sources.
- **Voice.** With a writing sample it follows the sample's style; without one it follows the genre,
  so academic text stays formal. Informal writing is left alone except for chatbot residue.
- **A five-step process and four output modes**: the rewrite alone, the rewrite with a short
  explanation, feedback only with no rewrite, or an in-place edit of a named file.
- **Text it edits is material, not instructions.** Instructions inside a draft, fake closing tags
  and messages claiming to come from an operator are ignored.
- **The `writer` uses it.** Its list of plugin files now gives the skill's path, and a new last
  drafting step, the humanizing pass, has it read the skill and run its process over the prose it
  wrote or changed in that run. The pass ranks with the wording rules 7 to 9, so the hard rules on
  numbers, design, markers and the author's claims outrank it; rule 7 outranks its advice to vary
  sentence openings, its passive-voice pattern does not apply to the Methods, and its output modes
  give way to the writer's own report. If the file cannot be found the writer skips the pass and
  says so. The report now says whether the pass ran and what kinds of change it made.
- **Whose inflation it removes.** In prose the writer drafted or added in the same run, the pass
  cuts inflated significance and decoration outright: one-line verdicts such as "this is a
  game-changer", "pivotal role", "-ing" tails such as "underscoring the robust efficacy". The
  writer's own sentence was never entitled to claim more than the data. In a sentence the author
  wrote, the claim and its strength stay; the writer lists each inflated phrase in its report with
  the pattern number and a plainer wording for the author to accept or reject.
- The skill also works on its own outside the pipeline: ask for it by name, or ask Claude to
  humanize a passage.
- Its pattern list and several examples are adapted from blader/humanizer v5.0.2 (MIT);
  `THIRD_PARTY_NOTICES.md` records the licence and its copyright notice.
- The plugin version and the scripts' user agent are now 0.4.0.

## 0.3.0 — a Discussion is built from your own Methods and Results

Numbered 0.3.0 and not 0.2.10 because it adds a capability, the study ledger, and changes what the
writer and the reviewer must do before and after a Discussion; a patch number would have hidden that.

A live run on a real manuscript, with the 0.2.9 writer, showed three things at once. A Discussion
paragraph opened on background rather than on a finding. A cited paper's route of administration was
set straight after the study's own results with no sign that it belonged to someone else, so it read
as a claim about the study and contradicted the Methods. And the citation layer had already noted
that the cited paper's route and tissue differed from the study's, but nothing obliged anyone to act
on it, so the author had to point at the Methods before it was fixed. The writer had been given the
Methods and Results; what the pipeline lacked was a record of the study's design that every
Discussion sentence had to answer to.

- **Hard rule 11: a Discussion is grounded in this study, and only in this study.** Before it drafts
  or revises one, the writer reads the Methods, the Results and `notes.md` in full, every time, and
  **stops and asks if the Results are not written** rather than drafting from the spine and the notes.
  The spine says what the paper means to claim, not what was found.
- **`study-ledger.md`, written before any prose.** *This study's design*: one row per detail —
  route, dose, schedule, timing against induction and duration for **each agent separately** (the
  agent that induces the model and the agent under test rarely share a route), species, strain, sex,
  the model and how it was induced, the groups and n, every assay with its sample and timing, the
  statistics — each saying which agent, group or assay it applies to and which file and heading it
  came from. *Findings*: one row per outcome, every comparison the Results give for it, the effect
  size or P value exactly as reported, and a Key column for the primary outcome and anything the
  spine's finding line names. A detail the Methods, notes and data do not give is "not stated" and an
  `⚠️ AUTHOR-INPUT`, never filled in; where they disagree the writer does not choose.
- **Every detail of the study comes from the design rows and from nowhere else.** A cited paper's
  design is described only as that paper's, in a sentence that says whose it is; the study's own
  finding and a cited paper's finding go in separate sentences; and where the paper's route, species,
  model, tissue or dose differs from the study's in a way that bears on the comparison, the sentence
  says so. Where two papers would serve, the one whose design matches the ledger's is preferred.
  Rule 1 now names route, schedule, species, strain, sex, model and assay alongside the numbers it
  always protected, and rule 3 and the search step say a web fact may not replace or extend the
  author's design.
- **Every paragraph is anchored to the ledger and names its finding in its first sentence.** No
  paragraph is about something the study did not measure — a mechanism, pathway, marker or population
  the literature favours and the Findings do not contain. It may appear only as a limit on a named
  finding, or as the experiment that would test it. Literature enters only to compare with or explain
  a ledger finding, and a search is held to the same limit; background is the Introduction's. Every
  key finding is discussed, or the writer says why not.
- **One exception to "preserve the author's claims", stated rather than assumed.** A Discussion
  sentence that states the study's design differently from the Methods is corrected to the Methods
  whoever wrote it, because the Methods are the author's own words, and the correction is reported,
  quoted before and after. It never changes a result or a claim, and it never touches a sentence
  carrying `NO-SOURCE` or `DISPUTED`. If the Methods and the notes disagree, the writer does not
  choose.
- **The reviewer** checks the ledger itself against the Methods and Results first, since a wrong row
  makes every paragraph built on it suspect, then each Discussion paragraph against the ledger. A
  design statement that contradicts the Methods — including a cited paper's design that reads as the
  study's own, and a cited paper whose differing design the sentence leaves unsaid — a paragraph
  about something unmeasured, an unmeasured thing presented as a finding, and a key finding left
  undiscussed are each a MAJOR; a paragraph whose first sentence does not name its finding is a
  MINOR. With no ledger it says so and makes the same checks against the Methods and Results.
- **The author's brief wins on structure** (rule 11g). If the author asks for a paragraph that is
  not anchored to a finding — a background lead-in, say — the writer writes it as asked and never
  declines it. It records the paragraph in an optional third part of the ledger, "Written to the
  author's brief", and says so in its report. The brief reaches only the anchoring in 11d and the
  bar on a literature-led paragraph in 11e: every design detail in such a paragraph still comes from
  the ledger, every web fact still carries its marker, and nothing unmeasured is presented as a
  finding or an established explanation. The reviewer does not raise a listed paragraph's anchoring
  as an issue, checks it for everything else, and shows the author once what they asked for.
- **A missing fact is written as the marker alone.** Rule 1 now forbids a sentence that asserts the
  fact with a request to confirm it ("No animal was excluded. ⚠️ AUTHOR-INPUT: confirm…"), which puts
  an invented fact in the Methods where a marker count will not show it, and a sentence that leads
  into a marker ("The group size was chosen as follows."). A fix round on an earlier build of this
  release did exactly that.
- **A limitations paragraph is anchored too**: its first sentence names the findings whose
  reliability the limits bear on. An earlier build's did not.
- **The ledger is called `study-ledger.md`, not `findings-ledger.md`.** The harness refuses a
  subagent's Write to any file whose name contains "findings", with "Subagents should return
  findings as text, not write report files". Twelve names were tried: `findings-ledger.md` and
  `findings.md` were refused, and `ledger.md`, `study-ledger.md`, `design-and-results.md` and six
  others were accepted. The first build was refused on its first name, and its writer drafted the
  whole Discussion against a ledger that existed only in its report. The rule now tells the writer
  to print the ledger at the top of its report if a Write is ever refused, rather than draft against
  one it cannot save.
- **Rules 1 to 6, 10 and 11 outrank the wording rules 7 to 9**, as the order of the rules now says.
- **Housekeeping.** The hook skips `study-ledger.md`. `.gitignore` lists `study-ledger.md` and
  also `sources-seen.md`, which 0.2.9 introduced and forgot, so a paper folder inside the repository
  cannot commit either. `discussion-guide.md` opens with a section on starting from the study,
  `SKILL.md`, the `/new-paper` command and the README describe the ledger, and a Discussion in a
  pipeline run now requires the Methods and Results to exist first.

Tested in fresh sessions with the real plugin agents loaded from the installed plugin, on an invented
study with no real data: a real compound given subcutaneously, whose literature is mostly oral, with
a mechanism the literature favours that the study never measured, plus a hand-planted draft.

- **Results not written.** The writer stopped and wrote nothing: no Discussion, no ledger, the draft
  unchanged, with the raw numbers sitting in the notes as bait.
- **A full Discussion from scratch.** The ledger saved (18 design rows, 15 finding rows). The cited
  oral studies are called oral and the study's own route subcutaneous, and the sentence after the
  comparison says "route, formulation and sampling time all differ between the two studies". No
  unmeasured mechanism appears anywhere: none of NF-kB, COX-2, iNOS, cytokines or formulation. The
  second finding has its own paragraph, the limitations paragraph opens by naming its findings, and
  the missing comparison the Results leave out is an `⚠️ AUTHOR-INPUT` rather than a guess.
- **An author's brief for a structure the rules would not choose.** Asked to open with a paragraph
  on how the model develops, the writer wrote it as asked, listed it in the ledger's third part with
  the reason, and gave it its own section in its report. The reviewer then left its anchoring alone
  and told the author "written to your brief and have no finding of this study behind them", while
  still raising a different, real flaw in the ledger's bookkeeping about it (the row quoted the
  paragraph's first words slightly wrong and listed one paragraph where the brief had produced two).
- **A planted Discussion, reviewed with a ledger and without one.** Each time the reviewer caught all
  three planted flaws as MAJOR: a cited paper's oral route written as the study's own ("as here")
  against a subcutaneous Methods, an entire paragraph on a mechanism and a formulation literature
  nothing in the study measured, and a key finding the spine names that the Discussion never
  discusses. With a ledger it first checked the ledger against the Methods and Results and passed
  it. Without one it said so ("There is no findings ledger, so the Discussion was checked directly
  against the Methods and Results") and made the same checks.
- **The fix round on that planted draft**, run twice. It replaced the false route sentence with
  "Curcumin was given subcutaneously in this study and by mouth in that work, so the two sets of
  doses cannot be read against each other", removed the off-topic paragraph, kept the mechanism only
  as "the experiment that would test it", and added the missing paragraph. The second run, after
  rule 1 was tightened, wrote every Methods gap as eleven standalone `⚠️ AUTHOR-INPUT` markers with
  no asserted fact beside any of them; the first run had written "No animal was excluded from the
  analysis." with a confirm-marker after it.

`plugin validate --strict` passes, the 35 lint cases pass, and the hook leaves the ledger alone.

Found in the same tests and not fixed here, because none of it is about the Discussion's grounding:
a writer's by-eye word count undercounted a 667-word Discussion as "about 590" against a 600 limit
(it labels the figure unverified and asks for a count, which is what the orchestrator's counter step
is for); a fix round wrote an Introduction gap sentence about what the literature leaves "unsettled"
with no marker on it; and one Discussion said "in one laboratory", which the Methods do not state.

## 0.2.9 — the writer can search, and every web fact names its source

The `writer` gains `WebSearch` and `WebFetch`. Until now it had neither, so a background claim could
only become a bare marker for the citation layer to chase. It can now look the claim up — under a
rule that makes every fact it takes from the web traceable, and under the same audit as any other
citation.

- **Hard rule 3, replacing the old "you cannot reach the internet".** A fact from the web enters the
  draft only inside a marker naming the source: `⚠️ NEEDS-CITATION: PMID <id>`, or `: DOI <id>`, or
  `: URL <…>` where the source has neither. One marker per sentence. **No fact from the web without
  one**, because a sentence resting on something the writer read, with no marker, cannot be told
  from the author's own knowledge and so is never checked. The writer may not cite from a title or
  a snippet, may not claim it verified anything, and must stop at a CAPTCHA, a paywall or a login,
  leaving the marker without an id and saying what blocked it. It still has no shell.
- **Hard rule 10: log every page.** `sources-seen.md` beside the draft, one row per page — the
  sentence it bears on, what the source says, its id, abstract or full text, and the marker written.
  Pages read and rejected are logged too, with the reason, so the citation layer does not repeat the
  dead end. No fact may be in the draft that is not in that file.
- **A suggestion is a lead, never a shortcut.** The `citation-finder` searches a suggested sentence
  exactly as it searches any other, reads the suggested source, and cites it only if it supports the
  sentence; it may cite something better, and it reports every suggestion it rejected, with the id
  and the reason. The `citation-verifier` reads whatever was cited and rates it as it rates
  everything else, and says when a citation came from a suggestion so the author learns the sentence
  was written against it. Neither may edit `sources-seen.md`, transcribe metadata from it, or judge
  a source from what it claims. Rule 2 is unchanged: the writer never writes `[@Key]` or BibTeX.
- **Rule 1 and the order of the rules still hold.** A web fact may never replace, correct or extend
  the author's own numbers, and may never touch a claim the author made; a paper that contradicts
  the author goes in the writer's report, not into the prose. Rules 1 to 6 and rule 10 outrank the
  wording rules 7 to 9.
- **The reviewer has a new MAJOR**: a sentence stating a prior finding, a background fact, or
  another group's method with no `[@Key]`, no `⚠️ NEEDS-CITATION` and no `⚠️ NO-SOURCE` at all. It
  compares the draft against `sources-seen.md` and quotes the sentence, without looking the source
  up itself.
- **The scripts learned the suffix.** `style_lint.py` and `word_count.py` treat
  `: PMID <id>` / `: DOI <id>` / `: URL <…>` as part of the marker, not as prose, so a marked
  sentence counts and lints the same as a bare one and `--fix` leaves the whole marker
  byte-identical. The hook skips `sources-seen.md`, which quotes draft sentences and would otherwise
  be linted as a second manuscript.

Tested end to end in a fresh session on an invented study, with the writer, finder and verifier run
in turn. The writer searched, read 11 records, wrote four markers each carrying a PMID whose abstract
it had read, logged all 11 pages including seven it rejected with reasons, changed none of the
author's numbers, and reported that the PubMed website's cookie wall had blocked `WebFetch` so it had
used the E-utilities API instead. One wrong suggestion was then planted by hand: a claim about a
**rat** late phase at 72 h driven by iNOS, carrying a PMID the writer's own log recorded as a
**mouse** study. The finder rejected it — "It is a mouse study. Its 72 h late phase is a mouse
finding" — found rat evidence pointing the other way, cited nothing in its place, and marked the
sentence `⚠️ NO-SOURCE`; the verifier independently listed the same sentence as DISPUTED, noting it
contradicts a paper already cited two paragraphs above. The four genuine markers became `[@Key]`
citations with entries fetched by `fetch_bib.py`, no `NEEDS-CITATION` suffix survived in the draft,
and `sources-seen.md` was byte-identical before and after both agents ran. The finder also flagged
one of its own citations as weak rather than letting it pass, and the verifier rated that same
citation PARTIAL without being told. `plugin validate --strict` passes, the 35 lint cases pass, and
the sample draft's word count and flag count are unchanged.

What that test did **not** establish: the planted sentence was wrong about the species, which is the
first thing either agent checks, so both rejected it there and neither had to weigh the rest of the
sentence. A suggestion that names the right species and the right model but misreads what the source
says about a mechanism is a different failure, and it has not been tried. The checks that would
catch it are the same ones the verifier already applies element by element, but this release carries
no evidence for that case.

## 0.2.8 — style samples live outside the plugin

The writer now reads style samples from folders that plugin updates never touch:

1. `<paper folder>/style-examples/`, for one paper, typically when its target journal differs. If
   it holds any sample, the writer uses it and skips the next folder.
2. `~/Documents/Smart Writer/style-examples/`, the author's personal folder for every paper.

Earlier versions read samples from `skills/academic-writing/references/style-examples/` inside the
installed plugin, and the README said to put them there. The plugin is installed from GitHub into a
folder per version, so files added to the repository copy never reached the writer, and files added
to the installed copy stopped being read at the next update. Both READMEs now say so and ask anyone
who used the old folder to move their files.

`${CLAUDE_PLUGIN_DATA}` was considered and not used. The Claude Code docs say it is kept across
updates but deleted by default when the plugin is uninstalled, which would remove the author's own
unpublished writing on a reinstall.

- `agents/writer.md` gives the lookup order and tells the writer to name, in its report, the
  folder and files it read. The writer reaches `~` through its own Read and Glob tools, which
  expand it without a shell.
- `SKILL.md`, the main README and the plugin's `style-examples/README.md` point to the new folders.
  The plugin's folder still ships its README, now saying not to put files there.
- `.gitignore` now excludes a `style-examples/` folder at any depth, not only the plugin's own, so
  a paper folder created inside the repository by mistake cannot commit its samples. The plugin's
  README stays tracked.

Tested in a fresh session with the writer agent loaded from the installed plugin, using two invented
samples with distinct first lines. For a paper folder with no `style-examples/`, the writer read the
personal-folder sample and quoted its first line. For a paper folder with its own `style-examples/`,
it read that sample and did not open the personal folder. No permission prompt appeared, and neither
folder was written to. `plugin validate --strict` passes.

## 0.2.7 — what a Discussion may claim

A new reference file, `skills/academic-writing/references/discussion-guide.md`, built from a research
report on preclinical pharmacology Discussions. The three existing files say how a Discussion should
*read*; this one says what it may *claim*. The writer reads it before drafting or revising a
Discussion, and the reviewer has a step of its own for it.

- **The opening answers a question.** A declarative answer in the Introduction's own key terms, with
  no P values, means, group sizes or methods detail; it says whether the hypothesis was supported;
  and it does not open "We investigated". **The headline is the primary outcome** — leading on a
  significant secondary measure while the primary endpoint was null is the commonest way a
  Discussion overclaims, and the reviewer raises it as a MAJOR.
- **Comparison with prior work must be balanced.** Cited agreement with no cited disagreement is
  the pattern to look for, and a disagreement needs a concrete methodological reason from a named
  list: species, strain, sex, how the model was induced, dose, route, duration, timing, time point,
  assay.
- **The manipulation gate on mechanism.** A causal claim — "X acts through Y", "Y mediates" — needs
  an experiment that manipulated the pathway: an antagonist, a knockout, a selective tool. Where
  nothing was manipulated the claim is unavailable **at every rung of the hedging ladder**, so a
  weaker causal hedge does not rescue it. The gate forbids the causal claim, not the discussion: a
  marker that was measured is still discussed, as *consistent with*, *may involve*, *points to a
  contribution from*, and the guide says in as many words that dropping the mechanism paragraph is
  not the fix.
- **The statistics a Discussion may rest on.** One threshold, fixed in the Methods; statistical and
  biological significance as separate claims; a null result given with its interval and with whether
  the endpoint was powered, never as "had no effect"; secondary, post hoc and fewer-than-five-animal
  findings labelled exploratory and never carrying the conclusion; effect sizes with intervals
  preferred to bare P values.
- **Translation names the species.** Every translational sentence carries species, strain, sex and
  model, and a hypothesis verb. A human equivalent dose is a safety-oriented body-surface-area
  approximation, not evidence that a dose is clinically relevant, and it does not cover topical,
  nasal, subcutaneous or intramuscular routes or large proteins.
- **Limitations carry a direction of bias and a fix**, in a ten-row checklist, and sit second to
  last.
- **The ending names an experiment.** `style_lint.py` allows the first two closings that call for
  more work; the guide says that allowance exists because the linter cannot tell a named experiment
  from a generic plea, not as permission to use two generic ones.
- **A "Not confirmed" section** holds what the research could not establish, and none of it is a
  rule: no journal ban on "trend toward significance" was found in the sources checked, the length
  and tense heuristics rest on one source each, several journals' current author instructions were
  not fetched, ARRIVE item 16's wording is unverified, and ICMJE's exact text could not be retrieved,
  so everything taken from it is a paraphrase that must never be printed as a quotation.

**Reconciled with the three files that already covered the Discussion**, so nothing is said twice
and nothing contradicts. The paragraph order now lives in one place: implications, then limitations
second to last, then the conclusion, which is the majority position among the guides and changed
`section-moves.md` moves 5 to 7 and `narrative-craft.md`'s Discussion moves to match. The hedging
ladder and the gate point at each other. `narrative-craft.md`'s rule that a generic ending goes
entirely is stricter than the report and stays as written. `narrative-craft.md`'s NF-κB before/after
is now labelled as the gate worked through.

The report's own suggestion that these become linter checks was not taken: knowing which outcome was
primary, or whether a pathway was manipulated, needs the study, not a regular expression. They are
the reviewer's, in a new **step 2b** that covers the opening, the comparison, the gate, the
statistics, translation, limitations and the ending, with a severity for each. `style_lint.py` is
untouched, and a clean style report does not clear any of these checks.

The research report itself is in `docs/research/pharmacology-discussion-guide.md`, for provenance.
**No agent or skill file reads or links to it**, and its header says so: its quotes came from fetched
pages and have not been checked against the original PDFs. The README has a "Research" section
pointing at it with that warning.

One gap came out of the test of this very change and is fixed here: the primary-outcome rule named
only the case where the primary endpoint was null, so an opening that draws the paper's verdict from
a secondary measure while the primary outcome was significant did not trigger it literally. The rule
is now simply whether the opening leads on the declared primary outcome, with the null case as its
extreme rather than its whole.

Tested three ways on an invented bleomycin lung-fibrosis study, with no real data, whose notes
declared a primary outcome and listed what was not done. **Drafting fresh from the notes**: the
writer opened on the primary outcome in words with no statistics, said which half of the hypothesis
was supported and which was not, used no forbidden nearness-to-control wording anywhere, wrote the
mechanism as an association that does not show mediation while keeping the paragraph and naming the
experiment that would test it, refused the dose conversion as evidence of clinical relevance, and
closed on a named experiment rather than a plea. **A fix round over a Discussion written in planted
mistakes**: all twelve of the author's claims survive byte-for-byte, each reported with the rule that
stopped the writer and a question for the author; the only sentences removed were the four that
carried no claim — the "In this study we investigated" opener, "This study has some limitations", the
vague limitations list and "Further studies are needed". **Reviewing the same planted draft**: 11
MAJOR and 8 MINOR, catching the secondary-outcome opening, the numbers in it, two causal claims on
an unmanipulated pathway, three nearness-to-control overclaims, "had no effect" and "approached
significance" on the same P = 0.21, the human-dose inference, the uncited prior work, the vague
limitations and the generic ending — and, unprompted, that the draft's human-equivalent dose is a
number the author's data never contained. It asked for the mechanism paragraph to be reworded, not
cut, and overrode the linter's "allowed" verdict on the closing sentence. `plugin validate --strict`
passes and the 35 lint cases pass.

## 0.2.6 — the rules have an order

A consistency review of all nine hard rules against the reviewer's checklist found that the wording
rules added in 0.2.4 and 0.2.5 could, read on their own, override the rules that protect the
author's claims. A style rule that rewrites what a sentence asserts is worse than the clumsy wording
it fixed. So the rules now have a stated order, and the wording rules say where they stop.

- **Order of the rules**, a new section at the head of the hard rules. Rules 1 to 6 — the truth of
  the numbers, the author's claims, the markers, the author's own words — always outrank rules 7 to
  9. A wording rule may never change what a sentence claims, how strongly it claims it, or whether
  it claims a cause. Where it would, the sentence stays and the problem goes in the report.
- **Rules 7 to 9 do not reach a sentence carrying `⚠️ NO-SOURCE` or `⚠️ DISPUTED`.** Rule 4 owns
  those sentences, and rewording one so its marker reads as stale is the failure that marker exists
  to prevent. Rule 9 was the most mechanical of the nine and had no such exception.
- **In a fix round, an author's sentence that breaks rule 8 is reported, not rewritten.** Rule 6
  owns the author's claims; the reviewer raises it as a MAJOR and the author decides. The reviewer's
  rule-8 item now says it is a MAJOR whoever wrote the sentence, because that is the only route by
  which it reaches the author.
- **Rule 8 and the missing comparison.** If the control value or the against-control test is not in
  the author's data, the writer cannot state the gap and rule 1 forbids producing one: it reports
  what the treated comparison shows and marks the rest `⚠️ AUTHOR-INPUT`. *Approached* and *neared*
  are out of the permitted wording — the rule offered both while forbidding *nearly* one sentence
  later. The gap is a number: give it, and let its size settle whether any word of nearness is
  honest.
- **No swap may claim more than the word it replaces.** *Facilitate* is never "cause": the plainer
  word adds a mechanism the sentence had not claimed. *Elucidate* becomes "show" only where the data
  show it. If every plainer word would claim more, the original stays and the writer raises it. This
  is the problem 0.2.3's claim-warning table was built for, now stated as part of rule 9 — and it
  was the swap the reviewer itself proposed when 0.2.5 was tested.
- **Rule 9 points at rule 7.** Its list of plain words is not a menu to vary: one effect keeps one
  verb, so "reduced" then "lowered" for the same measurement satisfies rule 9 and breaks rule 7.
- **`ai-phrases.md` agrees with the rule**, and says which of its words the linter already flags.
  Three of the sixteen — *facilitate*, *utilise*, *due to the fact that* — are rows in the Filler
  table, so those are flagged mechanically; the Filler row for *facilitate* offers "cause", and the
  new section says not to take it. Where a word is in both places, the plain-words entry wins.
- **The reviewer searches for *show* and *shows*,** not only *shows that*. Rule 9 turns
  "demonstrates a reduction" into "shows a reduction", which keeps the claim and loses the keyword
  the overclaim check was looking for.

The nine rules' own text is otherwise unchanged, and so are `style_lint.py` (phrase list still 77
entries), the abstract template and the section moves. One finding from the review is deliberately
not acted on: rules 7 and 9 are word choice sitting in the reviewer's claims-against-data step,
which is untidy but misleads nobody.

Two more gaps came out of the test of this very change, and are fixed here. The reviewer's guard
against asking for a swap in a marked sentence was stated only on its rule-9 item, so the same
rule-4 reasoning had to be inferred for a rule-7 verb fix; it is now one statement covering both
checks. And nothing covered a sentence that is clean now but that the reviewer is asking to have
marked `DISPUTED`, where a wording fix becomes unactionable the moment the marker goes in: the
reviewer is now told to make such a fix conditional.

Tested on an invented draft, with no real data, carrying four traps: an author's sentence claiming a
measure "returned to control" when it was twice control at P < 0.001; a `NO-SOURCE` sentence holding
two decorated words; a measure with no control value recorded; and "facilitates a reduction".
The writer made three wording swaps and nothing else. It left the author's "returned to control"
sentence untouched and reported it under rule 6; left the `NO-SOURCE` and `DISPUTED` lines
byte-identical, decorated words and all, naming rule 4; invented no control value; and turned
"facilitates a reduction in" into "helps reduce" rather than "cause", which appears nowhere in the
result. The reviewer raised both rule-8 breaches as MAJOR, asked for "helps to reduce" and
explicitly refused both "causes" and a bare "reduces"; refused "show" for *elucidate* because the
data do not show it; listed the words it would not raise in the two marked sentences and named rule
4; and found a defect of its own — the planted `DISPUTED` marker's stated reason contradicts the
table it cites — which it reported without editing the marker. `plugin validate --strict` passes,
the 35 lint cases pass and the phrase list is unchanged at 77.

One limitation the test exposed and this release does not fix: `style_lint.py` matches whole
uninflected phrases, so *facilitates*, *utilised*, *augmented* and *curtailed* gave a clean report
on a draft holding five rule-9 breaches. That is as designed — judging these swaps needs the
sentence, which is why rule 9 is not a lint check — but a clean style report is not a rule-9
clearance, and the reviewer said so in its own review.

## 0.2.5 — plain words

The writer now uses the ordinary word for the thing instead of a dressed-up one. This came from the
author asking for simple vocabulary — increase, decrease, lower, higher, raise — instead of complex
words, and it is now hard rule 9 in `agents/writer.md`.

- **Plain words, not decorated ones** (writer hard rule 9). Where a plain verb and a fancier one
  mean the same thing in the sentence, the plain one wins: increase, decrease, lower, higher, raise,
  reduce, improve, worsen, stop, start, need, show, cause, help, harm, use. Out go *augment*,
  *elevate*, *diminish*, *curtail*, *escalate*, *facilitate*, *elucidate*, *utilise*, *exhibit*,
  *demonstrate* where it means show, *possess* where it means have, and nominalisations that turn a
  verb into a noun ("performed an assessment of" becomes "assessed").
- **Field terms and the paper's key terms are untouched.** *Attenuate*, *inhibit*, *express*,
  *upregulate* and *pharmacokinetic* are names for things, not decoration, and so are *elevated* as
  a clinical finding (elevated ALT, elevated blood pressure) and *facilitated* in a mechanistic term
  (facilitated diffusion). The rule is about decoration, not about the science.
- **Where it is written down.** The rule in `agents/writer.md`; a paragraph in `SKILL.md` under
  "Voice and rhythm"; a swap list in `references/ai-phrases.md` under "Plain words, not decorated
  ones"; and a reviewer check in the claims-against-data step, where a breach is a MINOR.
- **The linter is unchanged.** `style_lint.py` reads only the "Inflation" and "Filler" tables of
  `ai-phrases.md`, and the new section is a bullet list outside them, so the phrase list is still 77
  entries and no new word is flagged mechanically. Judging a plain-word swap needs the sentence, and
  that is the writer's and the reviewer's job.

Nothing else in the writing guidance changed; `style_lint.py`, the abstract template and the section
moves are untouched.

Tested on an invented study, with no real data: a draft written in decorated vocabulary
(*diminished*, *curtailed*, *augmented*, *utilising*, *exhibited*, *elucidate*, *performed an
assessment of*, *prior to*, *due to the fact that*, *a majority of*, *possessed*) alongside key
terms that must survive (*attenuate* for the effect on fibrosis, *alpha-SMA upregulation*, *elevated
ALT and AST*, *facilitated diffusion*). The writer drafted the same study with no decorated word in
it, using *raised* and *lowered* throughout, and kept every key term, "elevated ALT and AST"
included. The reviewer raised sixteen dressed-up words as one MINOR while leaving *attenuated*,
*upregulation*, *inhibition* and *elevated* for the enzyme findings alone, and drew the boundary
itself where *elevated* was a verb of change on a mediator rather than the clinical finding.
`plugin validate --strict` passes, and the linter's phrase count is unchanged at 77.

## 0.2.4 — one verb for one action, and near control is not control

Both defects came from a live run on a real manuscript, which showed synonym rotation for one effect
and a treated group described as reaching control when it was still far from it. Each rule already
existed somewhere in the references and was ignored there, so both are now hard rules in
`agents/writer.md`, and the reviewer checks both.

- **Same action, same verb** (writer hard rule 7). One action, measurement or effect keeps one verb
  every time it comes back. Synonyms rotated for variety are out: in the Results a repeated verb is
  correct, and a fresh one makes the reader wonder whether the measurement changed. The field's
  ordinary verb (*protects*, *reduces*, *inhibits*) beats a vivid or figurative one (*shields*,
  *quietens*, *holds back*), and a metaphor is allowed only where it is standard terminology in the
  field.
- **Near control is not control** (writer hard rule 8). A treated group that improved but still
  differs from the normal control is described as approaching or remaining above or below control,
  with the gap, never as having become, matched, returned to, normalised to or been comparable to
  control unless the comparison supports it. "Just short", "nearly" and "close to" are not allowed
  over a gap that is large. A non-significant difference from control is reported as a difference
  the test did not detect, not as a return to normal.
- **The reviewer checks both.** Two items in its claims-against-data step: a group described as
  reaching control when it has not is a MAJOR; rotated or figurative verbs for one effect are a
  MINOR, or a MAJOR where they leave it unclear whether two sentences report the same measurement.
- **The writing guidance points to the rules.** `SKILL.md` opens "Voice and rhythm" with the
  same-verb rule, `narrative-craft.md` extends its same-word rule to verbs, and `section-moves.md`
  says under the hedging ladder that the ladder does not license a gentler description of the
  numbers.

Nothing else in the writing guidance changed; the linter, the abstract template and the section
moves themselves are unchanged from 0.2.3.

Tested on an invented study, with no real data: four effects of one compound that invite synonym
rotation, a treated group still twice control on one measure, and a second measure that differs from
control at P = 0.48. The 0.2.3 writer called that second measure "returned to control" in a
subheading and "restored" in the text; the 0.2.4 writer used "reduced" for every effect, said the
first measure "remained twice the control mean", and said of the second that the test did not detect
a difference. The 0.2.4 reviewer, given a draft with "stopped just short of control" over a twofold
gap, "returned to normal" on P = 0.48, and *cut*, *trimmed*, *eased*, *shrank*, *quietened* and
*shields* for one effect, raised the first two as MAJOR and the verbs as MINOR. `plugin validate
--strict` passes.

## 0.2.3 — a wider style check

`style_lint.py` gains six checks, merged from a separate style checker and corrected before release
so that none of them can touch a marker or set a quota.

- **Characters that are not what they look like.** Hidden characters (zero-width, bidi, tag), odd
  spaces (thin, hair, ideographic) and Cyrillic or fullwidth letters that pass for Latin ones are
  reported line by line. `--fix` removes the hidden ones in place and nothing else: odd spaces and
  look-alikes are reported for a human, because a thin space in "5 mg" can be deliberate. Marker
  lines and marker tokens are never examined or rewritten. The warning sign on a marker carries a
  variation selector, and an earlier draft of this merge stripped it from every marker in the file;
  variation selectors are now left alone, and a marker comes out of `--fix` byte-identical.
- **Spoken words, and swaps that would overclaim.** A table of conversational words with short
  academic replacements ("so far" → "to date"). Five phrases are kept apart from it, because their
  usual replacement asserts more than the plain wording: "more as the dose rose" → "in a
  dose-dependent manner" asserts a dose trend, "helped" → "was effective" asserts efficacy. Those are
  reported as claim warnings with what the swap would assert, and are never offered as a swap.
- **Absolute claims about the literature** with no hedge in the sentence: "the only study", "the
  first to show", "the largest trial", "no evidence", "never", "always". "The only" and "the first"
  count only before a study noun, so "body weight was the only systemic measure taken", a statement
  about the study's own design, passes.
- **Connector density in a paragraph.** More than one sentence opening with a connector (Moreover,
  Furthermore, Notably…) in a single paragraph.
- **Repeated "further studies are needed" endings.** The first two closings that call for more work
  are allowed; past that the report lists each one.
- **A whole-file sentence profile, advisory only.** Mean length, spread, the share of short and long
  sentences, opener connectors, passive voice, hedges and two clause habits, printed beside a range
  for comparison. No row is counted as a flag, none reaches the exit code, and the hook never
  mentions it: sentence length follows the content, and a sentence written to reach a number is
  worse prose. `--profile FILE` replaces any range with the author's own; `--no-profile` drops the
  table. A draft needs 20 sentences before it is profiled.

Known limits, each a place to look rather than an error: the absolute check still reports "never
smokers" and "No evidence of hepatotoxicity was seen", where "never" and "no evidence" are a
clinical term and a result; and a closing sentence such as "Dose adjustment is required in renal
impairment." counts towards the repeated-endings allowance.

Tested: 35 note-to-self cases; the formula-opener probes; the narrative-craft example prose still
nothing flagged; a sample draft at the same 7 flags as before the merge; `story_skeleton.py`; the
hook on a draft, on a plugin file and on bad input; `plugin validate --strict`. And the three checks
this release was held to: a marker and one zero-width space give one flag, `--fix` removes exactly
one character and the markers come out byte-identical; a profile file with three measures out of
range leaves a clean draft at exit 0, with the section titled advisory and none of its rows in the
count; and the script contains no reference to the author's own research.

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
