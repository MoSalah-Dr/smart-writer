# Smart Writer

A Claude Code plugin for writing biomedical and pharmacology papers, built around one rule: **no
reference metadata is ever written from memory.**

Every BibTeX entry is fetched from PubMed and Crossref by a script. Every reference is then checked
against those APIs for existence, metadata agreement and retraction. Every citation is then read by
a separate agent that judges whether the source actually supports the sentence citing it. The agent
that finds a problem is never the agent that can paper over it: the auditing agents have no Write or
Edit tool at all.

Drafting, formatting and review sit on top of that. Prose stays in Markdown with `[@Key]` markers
until Pandoc turns it into a Word file in the journal's style.

## Sections are drafted a paragraph at a time

Since 0.7.0 this is the default for every section except the Abstract, which is always drafted
whole. You approve a plan for the section — one line per paragraph, saying what it covers and its
point — and then each paragraph reaches you **already cited and already verified**: the writer
drafts it, the `citation-finder` sources it, the `citation-verifier` reads those sources and checks
they carry the sentences, and only then do you see it. A paragraph you approve is locked: nothing
changes its wording afterwards without being put to you first. You can still rewrite the wording
yourself, and the verifier quietly re-checks the sentences you changed, telling you only if a
citation no longer supports what the sentence now says.

**To get the old whole-section behaviour back**, put this line in `notes.md`:

```
drafting: section — all
```

Or name the sections you want drafted whole, leaving the rest paragraph by paragraph:

```
drafting: section — Methods, Results
```

Either way you can also just say so in the session — "draft the whole Discussion in one go", or
"go paragraph by paragraph for the Methods after all" — and that holds for the run. Whole-section
drafting is the pipeline exactly as it was before 0.7.0: nothing about it has changed.

Paragraph mode costs more. Every paragraph is a fresh run of the writer, and usually of the
citation layer too, so a ten-paragraph Discussion is over thirty agent runs. The loop is described
in full in `workflows/paragraph-mode.md`.

## What it does

| Step | Who | What you get |
|---|---|---|
| Plan a section | `writer` — no shell | `section-plan.md`: one line per paragraph, for you to approve |
| Draft or revise a section | `writer` — no shell | the story spine, then prose, a marker at every gap, and `sources-seen.md` |
| Count and lint | `word_count.py`, `style_lint.py` | the journal's word count; `style-report.md` |
| Source the claims | `citation-finder` | `[@Key]` markers, `references.bib`, `citation-log.md` |
| Audit the references | `citation-verifier` — cannot edit | `verify-report.md`, `citation-review.md`, and one report per paragraph |
| Review the paper | `reviewer` — cannot edit | `review.md`, MAJOR and MINOR, each with an action |
| Format | `format_refs.py` + Pandoc | a `.docx` in Vancouver, APA, AMA or Elsevier Harvard |
| Check the abbreviations, when you ask | `abbreviation-checker` — cannot edit | a table of every abbreviation that breaks a rule, and where |

**Humanizer** rewrites stiff or AI-sounding text so it reads as a careful person wrote it. It keeps
every number, citation, quotation and claim as it was, and adds nothing that is not in the original.
The `writer` runs it as the last step on the prose it wrote, below its hard rules, and says in its
report what it changed. You can also use it on its own: ask for it by name or ask Claude to humanize
a passage. See `skills/humanizer/SKILL.md`.

**Abbreviation checker** reads a draft and lists every abbreviation that breaks the skill's rules:
used before it is defined, defined twice, defined and never used again, opening a sentence, in the
title, or used in the abstract without being expanded there. It is not part of the pipeline: ask
for it when you want it ("check the abbreviations in my draft"). It has no Write or Edit tool, so
the changes are yours or the `writer`'s. See `agents/abbreviation-checker.md`.

The writer can search the literature, and every fact it takes from the web enters your draft inside
a marker naming the source — `⚠️ NEEDS-CITATION: PMID 14000216` — with every page it read logged in
`sources-seen.md` beside the draft. That marker is a **suggestion**, not a citation: the
`citation-finder` searches the sentence itself and may cite something else, and the
`citation-verifier` reads whatever was cited and decides whether it supports the sentence. A source
the writer suggested gets no shortcut, so a page it misread is caught in the same place as any other
bad citation.

The writer still never writes `[@Key]`, BibTeX or a reference list, never lets a paper it read
change your own numbers or claims, and has no shell. A sentence that rests on the literature with no
marker at all is a MAJOR for the reviewer, because nothing downstream would ever check it.

**A Discussion is built from your Methods and Results, not from the papers it finds.** Before it
writes one, the writer reads your Methods, your Results and `notes.md` — and **stops and asks if the
Results are not written yet** — then writes `study-ledger.md` beside the draft: this study's
design (route, dose, schedule, species, model, n and every assay, each agent separately, each row
saying where it came from) and every finding, exactly as your Results report it. Every Discussion
paragraph is anchored to a finding in that ledger and names it in its first sentence; every detail of
your study comes from the design rows and never from a paper it cites, whose own design is described
only as that paper's and with any difference from yours said out loud; nothing you did not measure
gets a paragraph; and the literature comes in only to compare with or explain a finding. **Your brief
wins on structure**: if you ask for a paragraph that is not anchored to a finding, the writer writes
it as asked, lists it in the ledger as written to your brief, and says so in its report; it never
declines your structure. The ledger is yours to read and correct, and the reviewer checks it against
your Methods and Results before it checks the Discussion against it.

## Install

Requires Claude Code.

```
claude plugin install smart-writer --marketplace MoSalah-Dr/smart-writer
```

Or in two steps, which also lets you browse what the marketplace offers:

```
claude plugin marketplace add MoSalah-Dr/smart-writer
claude plugin install smart-writer@smart-writer
```

Inside a session, the same thing as slash commands:

```
/plugin marketplace add MoSalah-Dr/smart-writer
/plugin install smart-writer@smart-writer
```

Confirm it loaded with `claude plugin list`. To remove it: `claude plugin uninstall smart-writer`.

Every version is a git tag and a [release](https://github.com/MoSalah-Dr/smart-writer/releases), and
`CHANGELOG.md` says what changed in each. To install one particular version rather than the latest,
add the marketplace at that tag — the tag fixes the plugin's code too, because this repository is
its own marketplace. A marketplace name can only be registered once, so the current one goes first;
removing it uninstalls the plugin and touches nothing in your paper folders.

```
claude plugin marketplace remove smart-writer
claude plugin install smart-writer --marketplace MoSalah-Dr/smart-writer#v0.2.1
```

Restart Claude Code afterwards: a running session keeps the version it started with.

## Requirements

- **Claude Code.** The one-step `--marketplace` install needs v2.1.292 or later; the two-step form
  works on older builds.
- **Python 3** on `PATH`. Every script uses the standard library only and needs no API key.
- **Pandoc 3**, for `format_refs.py` only. Everything else works without it. The script finds Pandoc
  on `PATH` or in the usual Windows install folder; `--pandoc` overrides.
- **Network access** to `eutils.ncbi.nlm.nih.gov`, `api.crossref.org` and `doi.org`.

Optionally set `SMART_WRITER_EMAIL` to a contact address. NCBI and Crossref use it to warn you
before rate-limiting an IP. Nothing is sent unless you set it, and no address is stored in the
plugin.

## Quick start

Make a folder for the paper and put two files in it:

- **`notes.md`** — your rough notes and data: doses, routes, buffers, group sizes, what was actually
  done. It does not need to be tidy, and a line like "ask the lab for the cage numbers" is useful
  rather than a problem. **This is the only place the writer may take facts from.**
- **`draft.md`** — the manuscript, with `# Introduction`, `# Methods`, `# Results`, `# Discussion`
  and `# References` headings.

Then:

```
/smart-writer:new-paper path/to/paper-folder
```

That runs the pipeline in order, reads every report from the file on disk rather than from what an
agent said, works out which issues are the writer's and which are yours, and stops after three
rounds. You can also run any single step by asking for it by name.

On first session start, the plugin automatically creates two folders under `~/Documents/Smart Writer/`
(on Windows, `C:\Users\<you>\Documents\Smart Writer\`), once — not per paper:

- **`Papers Examples/`** — three to five published papers by other authors, Q1 papers from your
  field whose prose and journal style you admire.
- **`My Papers Style/`** — two or three samples of your own past writing (papers, thesis chapters,
  grants) so the writer matches your personal voice.

The writer reads `Papers Examples/` first, then `My Papers Style/`, for rhythm, structure and voice,
and never copies wording. Until you add files, it writes to the plugin's defaults. For a paper aimed
at a different journal, a `Papers Examples/` or `My Papers Style/` folder inside that paper's folder
takes over for that paper alone.

No other folder is read. Before 0.5.0 the first folder was called `papers examples/`; the plugin
renames it for you at the next session start. An old `style-examples/` folder is no longer read at
all: move papers by other authors into `Papers Examples/` and your own writing into
`My Papers Style/`. Until you do, the plugin reminds you at each session start.

Those folders sit outside the plugin on purpose: every plugin update installs a fresh copy, so
anything put inside the plugin's own `Papers Examples/` folder stops being read at the next update.
Before 0.2.8 this README said to put them there. If you did, move them.

Before it drafts, the writer writes `story-spine.md` in the paper folder: the punchline in words, the
question the reader came for, at most three take-home messages in the order they will be told, and
the turn. Then it stops: `/new-paper` shows you the spine and drafts nothing until you approve it.
Argue with those five lines before the prose exists, because rewriting five lines is cheap and
rewriting an Introduction is not. `skills/academic-writing/references/narrative-craft.md`
explains the story structure the writer works to, and cites where each rule comes from.

## The markers

Four markers, and the pipeline will not clear the last three for you.

| Marker | Means | Who clears it |
|---|---|---|
| `⚠️ NEEDS-CITATION` | a claim that needs a source | the citation layer |
| `⚠️ NEEDS-CITATION: PMID …` | the same, with the source the writer found — a suggestion, not a citation | the citation layer |
| `⚠️ NO-SOURCE` | searched, nothing adequate found | **you** |
| `⚠️ AUTHOR-INPUT: …` | a fact only you have | **you** |
| `⚠️ DISPUTED: …` | evidence contradicts it, or its own citations do not carry it | **you, and only you** |

Markers pass into the formatted output as literal text, so they cannot be submitted by accident.
Clear them before submission. No agent may satisfy a marker by inventing something, and rewording
the sentence under a `DISPUTED` marker to make it look stale is the failure that marker exists to
prevent.

## Limitations

Read these before trusting any output.

- **Most sources are checked from the abstract.** Full text is read when it is openly available
  through Europe PMC or PMC; paywalled papers are not read at all. A claim that turns on a number in
  a results table may be checked against an abstract that does not contain it, and the reports say
  so when that happens.
- **Searches are not exhaustive.** A literature search reports how many hits it returned and how
  many it actually read. "I found none" is not proof that nothing exists, and the plugin is built to
  say which of the two it means.
- **A wrong field in the source record is reproduced faithfully.** Everything comes from PubMed or
  Crossref and nothing is typed by hand, so an author name misspelled in the indexed record appears
  misspelled in your `.bib`. Refetching will not fix it; you decide whether to match the record or
  override it.
- **`verify_refs.py` compares the first author only**, and matches titles fuzzily. A transposition
  further down an author list will pass.
- **The writer can search, but it cannot verify.** It reads abstracts and suggests a source in the
  marker; whether that source supports the sentence is settled later, by the `citation-verifier`. So
  a draft fresh from the writer may carry a suggested id that turns out to be wrong, and you see
  that in `citation-review.md` rather than in the draft. A claim of absence — "this has never been
  tested" — is still not citable by anyone: no search proves a negative, and the citation layer will
  tell you what it looked for rather than confirm it.
- **Biomedical and pharmacology, in English.** The search order, the reference priorities and the
  reporting checklists assume that field. Nothing stops you using it elsewhere, but the defaults
  will not fit.
- **It does not make or read figures.** It writes and checks legends; the images are yours.
- **Journal styles come from CSL files.** Four are bundled. Any other style means adding its `.csl`.
- **It is not a substitute for reading your sources.** It is a way of catching the citations that do
  not say what the sentence claims — not a reason to stop checking.

## Your responsibility

**You are the author. Verify everything before submission.** Specifically:

- Read every source the pipeline cites, at least once, before the paper goes out. The verification
  layer narrows what you must check; it does not remove the obligation.
- Resolve every marker. A draft with markers left in it is not finished, and they are deliberately
  impossible to miss.
- **Disclose your use of AI according to your target journal's policy**, and to your institution's.
  Policies differ and they change: most publishers now require a statement, many forbid listing an
  AI tool as an author, and some restrict AI-assisted writing in particular sections. Check the
  journal's current instructions for authors rather than assuming.
- The science, the claims and the decisions are yours. This plugin is built to hand decisions back
  to you rather than resolve them, and if it ever appears to have decided one for you, that is a bug
  worth reporting.

## Research

`docs/research/` holds the background research behind some of the writing rules, kept so you can see
where a rule came from and judge it yourself. The agents never read these files: they are provenance,
not instructions.

- `pharmacology-discussion-guide.md` — the report behind
  `skills/academic-writing/references/discussion-guide.md`, with its sources, its verification
  labels, and the items it could not confirm. Its quotes came from fetched pages and have not been
  checked against the original PDFs, so check any of them at the source before putting one in a
  manuscript.

## License and credits

Smart Writer is MIT-licensed — see `LICENSE`.

Three things in here are other people's work, and `THIRD_PARTY_NOTICES.md` records them properly:

- **The four CSL citation styles** under `skills/citations/references/csl/` come from the Citation
  Style Language project and are **CC BY-SA 3.0**, not MIT. They are share-alike: a modified style
  file you distribute has to stay under that licence, with its attribution intact.
- **The ARRIVE 2.0 checklist** follows the item numbering and names of the published guidelines
  (Percie du Sert et al., *PLoS Biology* 2020;18(7):e3000410), which are in the public domain under
  CC0. The explanatory wording in that file is this project's own, not the guidelines' text.
- **The humanizer skill's pattern list** and several of its examples are adapted from
  [blader/humanizer](https://github.com/blader/humanizer) v5.0.2, which is **MIT**-licensed.

None of them affects your manuscripts or anything the plugin writes for you.
