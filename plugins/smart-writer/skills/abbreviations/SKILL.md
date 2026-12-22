---
name: abbreviations
description: Audit biomedical abbreviations, definitions and usage in a manuscript on request.
---

Read the complete manuscript supplied by the author, including title, abstract and legends.
For draft.md follow the read-only input guard in workflows/codex.md at the plugin root.
For another filename, compare its SHA-256 before and after the audit. Stop and report any change.
For pasted text pass it directly.
Spawn the installed sw_abbreviation_checker in a fresh context and provide the complete text.
Ask for its six-rule audit. Return the full table, count and uncertainties without editing the
draft. If unavailable, report the missing role and ask the author to run the repository installer.
