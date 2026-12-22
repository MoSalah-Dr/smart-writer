# Smart Writer for Codex

[التثبيت والاستخدام بالعربي](README-AR.md) · [Claude Code edition](https://github.com/MoSalah-Dr/smart-writer/tree/main)

This branch ports Smart Writer 0.7.1 (ce27ef8) to the local Codex CLI. It includes five custom agent roles, a marketplace plugin, four lifecycle hooks, five skills, the paragraph workflow, six original Python utilities and four journal styles. The parent Codex session coordinates each run. See the [file-by-file comparison and test results](docs/CODEX-PORT.md).

## Install

Use a current Codex CLI with `codex plugin` and standalone custom agents. Tested on Linux with Codex CLI 0.179.0. Install Python 3.11+ on PATH. On Linux and macOS the hooks try `python3` then `python`. Windows uses `python`. Where appropriate substitute `python3` in every command below. Pandoc 3 is needed for Word. Sign in to Codex. Fetching and auditing publications requires network access to PubMed, Crossref, DOI and source providers.

```sh
git clone --branch codex-port --single-branch https://github.com/MoSalah-Dr/smart-writer.git smart-writer-codex
cd smart-writer-codex
python install.py
codex plugin list
```

Restart Codex in your **paper directory**. Review the plugin commands under `/hooks` and trust them if appropriate. The installer registers this checkout as a local marketplace, so keep it in place. It also installs five `sw_*.toml` files under `$CODEX_HOME/agents` (default `~/.codex/agents`). Codex discovers standalone roles separately from marketplace skills. For per-project roles use `python install.py --project /path/to/trusted-project` instead. The plugin stays user-wide. Agent-only registration uses `--agents-only`. The installer stops if an installed role has local changes.

To update an unmodified installation from fc1211d, 32bca3c, 0a3a5fa, efb9069, 72f1937 or 5cc249a, run `git pull --ff-only` and `python install.py` from this checkout, then restart Codex and review `/hooks` again. To uninstall, run `python install.py --remove` before deleting the checkout. Use the original project or agents-only options for either operation. Keep manuscripts and writing samples outside this repository.

## Use

Put study facts in `notes.md` and an optional existing manuscript in `draft.md`. In Codex, select a skill using the dollar menu or enter:

```text
$smart-writer:new-paper Use the Smart Writer agents to draft the Introduction in this folder. Target 600 words.
$smart-writer:abbreviations Check my draft and return the table only.
$smart-writer:humanizer Revise this passage without changing facts or citations.
$smart-writer:citations Use the finder and verifier for my existing draft.
```

The [orchestrator](plugins/smart-writer/skills/new-paper/SKILL.md) waits for approval of the story spine and section plan. It dispatches fresh agents for each paragraph, protects approved wording and stops after three revision rounds. The abstract is drafted whole. Set `drafting: section — Methods, Results` or `drafting: section — all` in notes for other whole sections. [Paragraph workflow](plugins/smart-writer/workflows/paragraph-mode.md) · [Codex handoffs and export](plugins/smart-writer/workflows/codex.md)

| Installed role | Responsibility |
|---|---|
| [sw_writer](plugins/smart-writer/agents/sw_writer.toml) | Spine, plan, study ledger, drafting and humanizing. Flags gaps and logs suggested sources. |
| [sw_citation_finder](plugins/smart-writer/agents/sw_citation_finder.toml) | Literature searches, script-only BibTeX, citations and change proposals. |
| [sw_citation_verifier](plugins/smart-writer/agents/sw_citation_verifier.toml) | Scope-specific or full evidence audit and meaning checks. |
| [sw_reviewer](plugins/smart-writer/agents/sw_reviewer.toml) | Data, logic, reporting and style review with MAJOR and MINOR actions. |
| [sw_abbreviation_checker](plugins/smart-writer/agents/sw_abbreviation_checker.toml) | Six-rule abbreviation audit on request. |

Only the finder retains the shell among child roles. The parent supplies texts, runs scripts and saves complete audit reports. Read-only duties are also specified in role instructions. Custom agents inherit the parent's sandbox and available integrations. These roles do not create separate OS security boundaries. Only the orchestrator follows the session model. Each child has a model and reasoning effort in its TOML. All five roles request Astra. The writer and reviewer use high effort and the other three use medium. They have not been benchmarked against Claude.

| Role | Original | Codex model | Reasoning |
|---|---|---|---|
| Writer | Opus | gpt-6.3-astra | high |
| Reviewer | Opus | gpt-6.3-astra | high |
| Citation finder | Sonnet | gpt-6.3-astra | medium |
| Citation verifier | Sonnet | gpt-6.3-astra | medium |
| Abbreviation checker | Sonnet | gpt-6.3-astra | medium |

Confirm that your Codex account lists gpt-6.3-astra before using any of the five roles. If a model is unavailable, select a supported model and effort in the corresponding installed TOML and restart Codex. Back up customizations outside the installation and reconcile them when upgrading.

**After installing or upgrading**, restart Codex and review all four Smart Writer commands under `/hooks`. The PreToolUse hook denies `apply_patch` for sw_reviewer, sw_citation_verifier and sw_abbreviation_checker when trusted and given the role name. This does not cover other tools or grant OS isolation. Use a read-only environment for these roles when the hook is unavailable. The parent also checks the paper tree for persistent changes. Use a dedicated folder without symbolic links and keep scratch files outside it.

SessionStart sets up `~/Documents/Smart Writer/Papers Examples` and `My Papers Style`. PostToolUse runs the linter after apply_patch within the working directory. Stop warns about unresolved markers in the most recently edited manuscript directly in that directory. Hooks require a compatible local client and trust. The workflow includes explicit checks for other edit paths.

## Author decisions

| Marker | Action |
|---|---|
| `NEEDS-CITATION` | The finder checks the claim and any suggested PMID before citing it. |
| `NO-SOURCE` | The author supplies evidence, narrows the claim or removes it. |
| `AUTHOR-INPUT` | The author supplies missing study facts. |
| `DISPUTED` | Only the author can resolve a conflict with the evidence. |

Keep the paper's hidden `.smart-writer` folder with the manuscript. It stores the text shown for approval and approved paragraphs. The orchestrator compares wording, order and citation keys after edits. Read the source evidence and approve any replacement explicitly. A preview marked UNVERIFIED DRAFT is available before review, even without a bibliography if there are no citation keys.

## Checks and limits

```sh
python -m unittest discover -s plugins/smart-writer -p "test_*.py" -v
python tests/codex_smoke.py
```

The second test uses an isolated Codex home and a loopback Responses fixture. It installs the plugin, checks the namespaced skills, exercises each role through the CLI, checks its instructions, requested model, reasoning effort and shell availability, attempts a real patch per role with a synthetic file in a temporary workspace, then removes the installation. No live model quality is assessed. For a live check try the abbreviation skill on “ALT increased. Alanine aminotransferase (ALT) decreased.” Expect first-use and sentence-opening flags without edits.

Metadata checks compare the first author, including collective names, and fuzzy title variants. Search coverage and full text may be limited. Read the actual evidence. The export gate validates reports against exact draft and bibliography bytes. It cannot authenticate reviewers or judge their conclusions. Resolve all unresolved markers and review the manuscript before submission. See [third-party notices](plugins/smart-writer/THIRD_PARTY_NOTICES.md).
