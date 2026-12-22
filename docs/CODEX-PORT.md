# Smart Writer for Codex • 0.7.1 port audit

This comparison uses [Claude Code 0.7.1](https://github.com/MoSalah-Dr/smart-writer/tree/ce27ef8912abd46fe6e82e7d64e4b57ec8236417). The table covers every tracked file in that revision. Matching paths and headings establish coverage. Model behavior still needs an authenticated trial.

## What runs where

- Codex loads a local marketplace and five skills. The former new-paper command is now the coordinating skill. The [installer](../install.py) registers the five TOML roles separately. The [model table](../README.md#use) lists the model and effort requested by each role. The parent uses the session model. If a model is unavailable, report it to the author before changing it.
- The parent resolves the installed plugin directory, supplies the actual writing guides and manuscript text, and saves reports. Only the finder has shell access among the five roles. The roles share the host sandbox. A trusted PreToolUse hook denies apply_patch for the three audit roles when Codex identifies the agent. A separate recursive check detects new, changed and deleted files and directories within the paper. It cannot see external files or reverted changes. It rejects symlinks and special files. See [handoffs and commands](../plugins/smart-writer/workflows/codex.md).
- [workflow.py](../plugins/smart-writer/workflow.py) initializes missing files, resolves drafting mode and checks approvals. The parent shows the selected lines to the author before recording approval. Whitespace may change and standalone dispute or citation markers may be inserted. Changed wording, punctuation, citation keys or the order of approved paragraphs requires attention.
- The parent checks audit inputs before accepting a report. Reports require the expected headings and a completion marker. Paragraph reports have separate paths with round numbers 1–3. A fresh audit invalidates old structured verdicts. These checks cannot tell whether the reviewer read the evidence.
- [sw.py](../plugins/smart-writer/sw.py) runs manuscript checks, reference retrieval, verification and Word export. A preview can omit a bibliography when there are no citations. A checked Word file requires a current metadata pass, coverage confirmation and supporting evidence at each citation occurrence. Recheck after editing the manuscript or bibliography.
- [handoff.py](../plugins/smart-writer/handoff.py) selects samples independently for each style folder and groups source requests without merging citation decisions. The optional --pubmed lookup sends only validated PMIDs. Abstracts alone may be insufficient. Check the actual version, retraction status and full text when needed.
- Trusted SessionStart, PostToolUse and Stop hooks assist with setup, style and unresolved markers. Run the explicit checks for edits outside the hooked operation or working directory.

## Verification

Run these commands from the repository root with Python 3.11+, Pandoc 3 and a Codex CLI supporting local plugins. The inventory needs Git history containing the baseline commit. The smoke test needs local loopback access.

```sh
python tests/port_inventory.py
python tests/upgrade_roles.py
python -m unittest discover -s plugins/smart-writer -p "test_*.py"
python tests/codex_smoke.py
```

| Check | Observed result |
|---|---|
| Local suite | 55 tests passed, including approvals, report integrity, metadata, hooks and Word conversion. |
| Codex CLI 0.179.0 on Ubuntu 22.04 | Installed and removed in an isolated home. All five role dispatches used the configured model, reasoning effort and shell settings with simulated model responses. In a writable temporary workspace, the actual CLI rejected patch requests from all three audit roles and allowed writer and finder patches. The fixture only trusts hooks in its disposable Codex home. |
| Upgrade | Managed agent files from fc1211d, 32bca3c, 0a3a5fa efb9069 and 5cc249a upgraded. Custom edits stopped replacement. A full installation over 0a3a5fa refreshed the cached workflow script. |
| Public [RECOVERY paper](https://pubmed.ncbi.nlm.nih.gov/32678530/) | Retrieved PMID 32678530 and DOI 10.1056/NEJMoa2021436. The fetcher used PubMed's 26 authors when Crossref supplied none. The metadata verification report returned PASS with zero warnings and failures. |
| Word round trip | Pandoc read back the sample effect estimate and confidence interval in all four styles. The export test reused existing manual verdicts for the same draft. It did not repeat the scientific review. |
| Live generation | The CLI could not refresh its sign-in token. Access to GPT-6.3 Astra and the quality of a live five-role run remain unverified. |

## File inventory

[The inventory script](../tests/port_inventory.py) pairs each original path with one destination, normalizes text line endings, and checks headings, original script flags, hook event names, model fields, guide links, CSL files and notices. Codex-only helpers and tests are additional files.

| Claude Code path | Codex path | Comparison |
|---|---|---|
| `.claude-plugin/marketplace.json` | `.agents/plugins/marketplace.json` | adapted |
| `.claude-plugin/plugin.json` | `plugins/smart-writer/plugin.json` | adapted |
| `.gitignore` | `.gitignore` | adapted |
| `CHANGELOG.md` | `CHANGELOG.md` | identical |
| `LICENSE` | `LICENSE` | identical |
| `README.md` | `README.md` | adapted |
| `THIRD_PARTY_NOTICES.md` | `THIRD_PARTY_NOTICES.md` | identical |
| `agents/abbreviation-checker.md` | `plugins/smart-writer/agents/sw_abbreviation_checker.toml` | adapted |
| `agents/citation-finder.md` | `plugins/smart-writer/agents/sw_citation_finder.toml` | adapted |
| `agents/citation-verifier.md` | `plugins/smart-writer/agents/sw_citation_verifier.toml` | adapted |
| `agents/reviewer.md` | `plugins/smart-writer/agents/sw_reviewer.toml` | adapted |
| `agents/writer.md` | `plugins/smart-writer/agents/sw_writer.toml` | adapted |
| `assets/icon.png` | `plugins/smart-writer/assets/icon.png` | identical |
| `commands/new-paper.md` | `plugins/smart-writer/skills/new-paper/SKILL.md` | adapted |
| `docs/research/pharmacology-discussion-guide.md` | `docs/research/pharmacology-discussion-guide.md` | identical |
| `hooks/hooks.json` | `plugins/smart-writer/hooks/hooks.json` | adapted |
| `hooks/pipeline_hook.py` | `plugins/smart-writer/hooks/pipeline_hook.py` | adapted |
| `skills/academic-writing/SKILL.md` | `plugins/smart-writer/skills/academic-writing/SKILL.md` | adapted |
| `skills/academic-writing/references/Papers Examples/README.md` | `plugins/smart-writer/skills/academic-writing/references/Papers Examples/README.md` | identical |
| `skills/academic-writing/references/ai-phrases.md` | `plugins/smart-writer/skills/academic-writing/references/ai-phrases.md` | identical |
| `skills/academic-writing/references/arrive-2.md` | `plugins/smart-writer/skills/academic-writing/references/arrive-2.md` | identical |
| `skills/academic-writing/references/discussion-guide.md` | `plugins/smart-writer/skills/academic-writing/references/discussion-guide.md` | adapted |
| `skills/academic-writing/references/figure-legends.md` | `plugins/smart-writer/skills/academic-writing/references/figure-legends.md` | identical |
| `skills/academic-writing/references/narrative-craft.md` | `plugins/smart-writer/skills/academic-writing/references/narrative-craft.md` | adapted |
| `skills/academic-writing/references/section-moves.md` | `plugins/smart-writer/skills/academic-writing/references/section-moves.md` | adapted |
| `skills/academic-writing/scripts/story_skeleton.py` | `plugins/smart-writer/skills/academic-writing/scripts/story_skeleton.py` | identical |
| `skills/academic-writing/scripts/style_lint.py` | `plugins/smart-writer/skills/academic-writing/scripts/style_lint.py` | identical |
| `skills/academic-writing/scripts/word_count.py` | `plugins/smart-writer/skills/academic-writing/scripts/word_count.py` | identical |
| `skills/citations/SKILL.md` | `plugins/smart-writer/skills/citations/SKILL.md` | adapted |
| `skills/citations/references/csl/american-medical-association.csl` | `plugins/smart-writer/skills/citations/references/csl/american-medical-association.csl` | identical |
| `skills/citations/references/csl/apa.csl` | `plugins/smart-writer/skills/citations/references/csl/apa.csl` | identical |
| `skills/citations/references/csl/elsevier-harvard.csl` | `plugins/smart-writer/skills/citations/references/csl/elsevier-harvard.csl` | identical |
| `skills/citations/references/csl/vancouver.csl` | `plugins/smart-writer/skills/citations/references/csl/vancouver.csl` | identical |
| `skills/citations/scripts/fetch_bib.py` | `plugins/smart-writer/skills/citations/scripts/fetch_bib.py` | adapted |
| `skills/citations/scripts/format_refs.py` | `plugins/smart-writer/skills/citations/scripts/format_refs.py` | identical |
| `skills/citations/scripts/verify_refs.py` | `plugins/smart-writer/skills/citations/scripts/verify_refs.py` | adapted |
| `skills/humanizer/SKILL.md` | `plugins/smart-writer/skills/humanizer/SKILL.md` | identical |
| `workflows/paragraph-mode.md` | `plugins/smart-writer/workflows/paragraph-mode.md` | adapted |

38 tracked paths checked, 18 unchanged.
