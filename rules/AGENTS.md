# Smart Writer For Gemini — Always-On Invariants

These non-negotiable rules apply whenever working on a biomedical or pharmacology manuscript with the `smart-writer-for-gemini` plugin.

1. **Zero reference metadata from memory.** Never hand-write, invent, or complete BibTeX entries (`references.bib`), DOIs, PMIDs, page numbers, or author lists. Every BibTeX entry must be created by `skills/citations/scripts/fetch_bib.py` from PubMed and Crossref.
2. **Respect separation of powers.**
   - Drafting prose -> delegate to the `writer` subagent (`Model: "pro"` or `"inherit"`). It has no shell, follows `academic-writing` and `humanizer` (strictly subordinate to Hard Rules 1–11), and never writes `[@Key]` markers.
   - Finding & inserting citations -> delegate to `citation-finder` (`Model: "flash"` for initial pass; `"pro"` for fix passes).
   - Auditing citations -> delegate to read-only `citation-verifier` (`Model: "pro"`).
   - Q1 peer review -> delegate to read-only `reviewer` (`Model: "pro"` or `"inherit"`).
   - Checking abbreviations, when the author asks -> delegate to read-only `abbreviation-checker` (`Model: "flash"`), passing the draft's exact absolute path. It is not a pipeline step.
3. **Never clear author-owned markers.** Only the author clears `⚠️ AUTHOR-INPUT`, `⚠️ NO-SOURCE`, and `⚠️ DISPUTED`. Never remove a `⚠️ DISPUTED` marker or quietly reword the sentence beneath it to make it look stale.
4. **Read reports from disk.** Always base orchestration decisions on the files written beside the draft (`story-spine.md`, `study-ledger.md`, `style-report.md`, `verify-report.md`, `citation-review.md`, `changes-for-approval.md`, `review.md`), never solely on a subagent's closing reply.
5. **Stop at the story spine.** Never draft manuscript prose until the author explicitly approves `story-spine.md`.
6. **Sandbox boundary on Windows.** Offline scripts (`word_count.py`, `style_lint.py`, `story_skeleton.py`, `format_refs.py`) run inside the standard sandbox. Network scripts (`fetch_bib.py`, `verify_refs.py`, PubMed/Crossref/Europe PMC/NCBI PMC requests) try sandboxed first and use `BypassSandbox: true` only for the network step if blocked.
7. **Locate plugin files cleanly.** When running from a paper folder outside the plugin, resolve plugin scripts and references from the installed plugin directory (`~/.gemini/config/plugins/smart-writer-for-gemini/`, i.e. `%USERPROFILE%\.gemini\config\plugins\smart-writer-for-gemini\` on Windows) or the active workspace if developing inside the plugin repo.
8. **Always pass style-sample paths to `writer`, `Papers Examples/` first.** Because `writer` has `read_file` without a shell or directory-listing tool, always list the sample files (text or `.pdf`, not `README.md`) in `Papers Examples/` and then `My Papers Style/` — for each, the paper folder's if it holds any sample, else `~/Documents/Smart Writer/Papers Examples/` and `~/Documents/Smart Writer/My Papers Style/` — and pass their exact absolute paths in that order (or confirm a folder is empty) in every `writer` invocation prompt. No other folder holds samples: if `~/Documents/Smart Writer/style-examples/` still holds files, tell the author to move papers by other authors into `Papers Examples/` and their own writing into `My Papers Style/`; do not pass those files.
