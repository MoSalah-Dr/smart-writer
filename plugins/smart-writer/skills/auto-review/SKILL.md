---
name: auto-review
description: Run Smart Writer automatically from a brief and an authorized PubMed query or PMID list through independent Astra review and checked Word export. Use for explicitly unattended narrative reviews.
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


Use for explicit automatic runs only. This is a narrative synthesis of selected PubMed abstracts.
Never describe it as a systematic review or a clinical recommendation.

1. Use a fresh local directory or an existing auto-run project for a retry. Preserve all author files.
   Save the scope and intended length in notes.md. Use supplied numeric PMIDs in ids.txt, one per
   line, or a public PubMed search expression in query.txt. Only search terms authorized for public
   lookup belong in query.txt. Use topic terms only. Never paste private notes into a public query.
   If no folder is specified create one in the current workspace. Never claim that selected papers
   are independent, or that a search was comprehensive. A supplied list overrides the query.
2. Run Python 3.11+ from a signed-in Codex CLI environment. ROOT is two levels above this file's folder.
   Use python "<ROOT>/sw.py" auto "<paper>" --all-styles
   For a requested long review add --minimum 3200. The optional --papers cap defaults to 30 and is
   used only with query.txt. The optional --limit is a main-text maximum. Choose a single style
   via --style vancouver, apa, american-medical-association or elsevier-harvard instead of --all-styles.
3. Allow the program to finish. Each configured Astra role is run as a separate noninteractive
   read-only Codex session, with a role-specific structured prompt. The parent manages the network,
   exact citation keys, review decisions, reports, revisions and export. Do not invoke duplicate
   agents in parallel. The automated mode uses neither private style samples nor approval locks.
4. Read auto-run/run.json. Require complete status, inspect the named round's reports and actual
   Word files, and report word counts, evidence scope, styles and outstanding limitations. If a
   service was temporarily unavailable, retry the same command. Never invent model responses or
   downgrade a warning. A metadata warning, missing source, dispute or failed review must be
   resolved before export. Do not clear author disputes. Keep the interactive workflow for
   original studies, external data, custom journal instructions or paragraph-by-paragraph approval.
