# Smart Writer For Gemini

> **Branch note:** This `gemini-antigravity` branch is **Smart Writer For Gemini** (`smart-writer-for-gemini`), the native **Antigravity + Gemini models** edition of Smart Writer. The untouched original Claude Code plugin remains on the `main` branch.

An Antigravity plugin tuned for **Gemini models** for drafting, citing, verifying, and peer-reviewing biomedical and pharmacology manuscripts — built around one non-negotiable rule: **no reference metadata is ever written from memory.**

Every BibTeX entry is fetched from PubMed and Crossref by script (`fetch_bib.py`). Every reference is checked against those APIs for existence, metadata agreement, and retraction (`verify_refs.py`). Every citation is then audited by an independent read-only agent that reads the primary source and judges whether it actually supports the sentence citing it. The agent that finds a problem never has `edit_file` or `write_file` to paper over it.

## Architecture & Gemini Model Routing

| Step | Subagent / Script | Gemini Model Tier | Permissions | Deliverable |
|---|---|---|---|---|
| Orchestrate pipeline | `new-paper` skill | `inherit` (main agent) | Orchestrator + offline scripts | Spine gate, snapshots, `⚠️ DISPUTED` insertion |
| Draft or revise prose | `writer` | `pro` / `inherit` | No shell (`run_command`) | `story-spine.md`, `study-ledger.md`, draft prose, `sources-seen.md` |
| Count, lint & skeleton | `word_count.py`, `style_lint.py`, `story_skeleton.py` | Local Python (sandboxed) | Offline | Word count, `style-report.md`, `story-skeleton.md` |
| Source claims | `citation-finder` | `flash` (initial) / `pro` (fix rounds) | Shell + `fetch_bib.py` | `[@Key]` markers, `references.bib`, `citation-log.md`, `changes-for-approval.md` |
| Audit references | `citation-verifier` | `pro` | **Read-only** (no `edit_file`/`write_file`) | `verify-report.md`, `citation-review.md` |
| Q1 peer review | `reviewer` | `pro` / `inherit` | **Read-only** (no `edit_file`/`write_file`) | `review.md` (MAJOR / MINOR + DISPUTED nominations) |
| Check abbreviations (on request) | `abbreviation-checker` | `flash` | **Read-only** (`read_file` only) | A table of every abbreviation that breaks a rule, and where |
| Format `.docx` | `format_refs.py` + Pandoc | Local Python (sandboxed) | Offline | `.docx` in Vancouver, APA, AMA, or Elsevier Harvard |

## What changed for Gemini & Antigravity

- **Native Antigravity manifest & layout:** root `plugin.json`, root `hooks.json`, always-on guardrails in `rules/AGENTS.md`, and `commands/new-paper.md` converted into the `skills/new-paper/SKILL.md` orchestrator skill.
- **Native Antigravity lifecycle hooks (`hooks.json` + `hooks/pipeline_hook.py`):**
  - `SessionStart` automatically creates `~/Documents/Smart Writer/Papers Examples/` (for papers by other authors, the journal models) and `~/Documents/Smart Writer/My Papers Style/` (for your own past writing), each with a starter `README.md`, if they do not exist yet. It renames a `papers examples/` folder from an earlier version to `Papers Examples/`, files and all.
  - `PostToolUse` (`edit_file|write_file`) automatically runs `style_lint.py` on manuscript drafts (skipping plugin trees and report files) and counts unresolved markers, emitting strict protojson (`{}`).
  - `PreInvocation` relays the one-shot lint and marker summary via `injectSteps` (`systemMessage`) cleanly without clobbering tool results or looping.
  - `Stop` always fails open (`{"decision": "allow"}`) so it never blocks a session.
- **Gemini-tuned subagent prompts (`agents/*.md`) + bundled `humanizer` skill:** structured XML sections (`<priority_hierarchy>`, `<hard_rules>`, `<workflow>`, `<calibration>`, `<output_contract>`) with Antigravity native tool grants (`read_file`, `edit_file`, `write_file`, `run_command`, `manage_task`, `search_web`), zero `${CLAUDE_PLUGIN_ROOT}` placeholders, and the MIT-licensed [blader/humanizer](https://github.com/blader/humanizer) v5.0.2 skill (`skills/humanizer/SKILL.md`) wired into `writer` under strict biomedical precedence guardrails to strip AI prose tells without altering scientific claims, numbers, or markers.
- **Scientific Literature plugin synergy:** `citation-finder` and `citation-verifier` integrate smoothly with Antigravity's `scientific-literature` plugin (`pubmed-database`, `literature-search-europepmc`, `literature-search-openalex`, and optional `citation-check-viewer` sidecar visualization) while keeping `fetch_bib.py` and `verify_refs.py` as the sole authority for `references.bib`.
- **Windows sandbox split:** offline scripts run inside the standard Antigravity sandbox; network API steps (`fetch_bib.py`, `verify_refs.py`, NCBI/Europe PMC fetches) request unsandboxed execution only for the network step.

## Install in Antigravity

Copy this branch's contents into your Antigravity plugins directory:

- **Windows:** `%USERPROFILE%\.gemini\config\plugins\smart-writer-for-gemini\`
- **macOS / Linux:** `~/.gemini/config/plugins/smart-writer-for-gemini/`

Antigravity discovers the plugin automatically on the next turn. You can inspect or toggle it from **Customizations → Plugins**.

## Requirements

- **Antigravity** (with Gemini models such as Gemini Pro / Flash / Neon).
- **Python 3** on `PATH` (standard library only; zero `pip` packages and no API keys required).
- **Pandoc 3**, for `format_refs.py` `.docx` export only.
- **Network access** to `eutils.ncbi.nlm.nih.gov`, `api.crossref.org`, `doi.org`, `www.ebi.ac.uk`, and `api.openalex.org`.
- Optional: set `SMART_WRITER_EMAIL` to a contact email for NCBI/Crossref polite-pool headers.

## Quick start

Create a paper folder containing:
- **`notes.md`** — your raw study notes, doses, routes, sample sizes, and results (the sole source of study facts for `writer`).
- **`draft.md`** — your manuscript with `# Introduction`, `# Methods`, `# Results`, `# Discussion`, and `# References` headings.

Then ask Antigravity:
> Run the Smart Writer `new-paper` pipeline on `path/to/paper-folder` to draft the Introduction for *British Journal of Pharmacology* (limit 4500 words).

On first session start, the plugin automatically creates two folders under `~/Documents/Smart Writer/` (Windows: `C:\Users\<you>\Documents\Smart Writer\`), each with a starter guide:
- **`Papers Examples/`** — drop 3–5 published Q1 papers by other authors, from your field, whose prose and structure you admire.
- **`My Papers Style/`** — drop 2–3 samples of your own past writing (papers, thesis chapters, grants) so `writer` learns your personal voice.

The orchestrator passes the `writer` the samples in `Papers Examples/` first, then those in `My Papers Style/`. To override either category for one specific manuscript targeting a different journal, place a `Papers Examples/` or `My Papers Style/` folder inside `<paper-folder>/`. No other folder is read: an old `style-examples/` folder is ignored, so move its files into these two.

## The markers

| Marker | Meaning | Who clears it |
|---|---|---|
| `⚠️ NEEDS-CITATION` | Claim needing a citation | `citation-finder` |
| `⚠️ NEEDS-CITATION: PMID …` | Writer-suggested lead (never a shortcut) | `citation-finder` |
| `⚠️ NO-SOURCE` | Searched, nothing adequate found | **Author** |
| `⚠️ AUTHOR-INPUT: …` | Fact only the author knows | **Author** |
| `⚠️ DISPUTED: …` | Contradicted by evidence or unsupported by its citations | **Author only** |

Markers pass literally into formatted `.docx` output so unfinished claims cannot slip into submission.

## Keeping `gemini-antigravity` in sync with `main`

This branch shares all writing rules, reference guides, CSL files, and Python scripts with `main`
and adapts only the Antigravity/Gemini wrapper layer. When you release a new version on `main`:

1. **Merge `main` into `gemini-antigravity` without auto-committing:**
   ```bash
   git checkout gemini-antigravity
   git merge --no-commit --no-ff main
   ```
   All shared files (`skills/academic-writing/SKILL.md`, `references/*`, `scripts/*`,
   `skills/citations/scripts/*`, `csl/*`, `CHANGELOG.md`, `docs/*`) merge automatically.

2. **Handle the platform-specific files only when `main` changed them:**
   - **Keep deleted (`git rm`):** `.claude-plugin/*`, `commands/new-paper.md`, `hooks/hooks.json`.
   - **Port rule changes manually (preserving Antigravity frontmatter/tools/XML):**
     - `agents/*.md` ← port any new hard rules or checklist items from `main:agents/*.md`
     - `skills/new-paper/SKILL.md` ← port orchestrator changes from `main:commands/new-paper.md`
     - `hooks/pipeline_hook.py` & `hooks.json` ← port hook behavior while keeping camelCase stdin and strict protojson stdout
     - `plugin.json` ← bump `"version"` to `"<main-version>-gemini.1"`
     - `skills/citations/SKILL.md` & `README.md` ← keep the Gemini/Antigravity additions

3. **Verify parity and reinstall locally:**
   ```bash
   python scripts/check_sync.py
   git commit -m "Sync Smart Writer For Gemini with main v<version>"
   git push origin gemini-antigravity
   python scripts/check_sync.py --install
   ```
   `scripts/check_sync.py` checks that all commits on `main` are merged, every shared file is
   identical to `main`, `plugin.json` matches `main`'s base version with only allowed Antigravity
   keys, `hooks.json` and Python scripts are valid, and zero `${CLAUDE_PLUGIN_ROOT}` placeholders
   remain.

## License and credits

Smart Writer is MIT-licensed — see [LICENSE](LICENSE). Third-party CSL styles (CC BY-SA 3.0) and ARRIVE 2.0 attribution are documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
