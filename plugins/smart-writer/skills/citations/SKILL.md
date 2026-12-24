---
name: citations
description: Use when a manuscript draft needs citations found, inserted, or formatted, or when a reference list must be built for a biomedical/pharmacology paper.
---

# Citations

## In-text citation format

For manuscript prose in chat, Markdown, previews and Word, place each complete in-text
citation in bold immediately before the sentence's final punctuation. Keep the final
punctuation outside bold, with no intervening space. Use `Claim **[@Key]**.` or
`Claim **[@A; @B]**.` in Pandoc Markdown. In readable author–year text show the
verified citation as **(Author et al., Year)**. Include all parentheses, numbers and
separators in bold. Avoid narrative citations. Split claims with different sources into
separate sentences so each citation supports its own claim. Preserve existing keys and
approval locks. Do not apply this formatting to bibliography entries or audit logs.


Find, verify, insert and log citations for a biomedical or pharmacology manuscript.
Every reference must be real, checked against a database, and traceable in the log.

## Outputs

- The draft, with bold in-text markers `**[@Key]**` inserted before sentence stops.
- `references.bib`: one BibTeX entry per cited work.
- `citation-log.md`: one row per citation (see step 6).
- `verify-report.md` and `citation-review.md`: written by the verification layer.
- `changes-for-approval.md`: every wording change a fix run made, awaiting the author's approval.
- `sources-seen.md`: written by the `writer`, not by this layer — the pages it read while drafting.
  Read it; never edit it.

Create `references.bib` and `citation-log.md` next to the draft if they do not exist.
If they exist, append to them; never delete or overwrite existing entries.

## Running the loop

Finder, then verifier, then the finder again on the review while the verifier still reports something
actionable. Two rounds is typical; stop at three.

**Read `verify-report.md`, `citation-review.md` and `changes-for-approval.md` from disk at every
decision point; never decide from an agent's closing message.** Save the full report from a read-only role first. Follow `workflows/codex.md` for the handoff.

Check two things yourself, because no agent is positioned to:

- **Did the prose survive?** A fix that narrows a sentence until it is trivially supportable passes
  every support check and still costs the paragraph its point. Nothing in `changes-for-approval.md`
  is approved until you say so.
- **Are the `⚠️ NO-SOURCE` sentences still there?** They are author decisions and pass into the
  formatted output as literal text. Clear them before submission.

## 1. Identify claims

Read the whole draft. Mark every sentence that states a fact that is not common knowledge, a prior
finding by others, or a method, scale, assay, guideline or software developed by others.

A `⚠️ NEEDS-CITATION` marker from the `writer` is a claim to source: cite it, then delete the marker.
The marker may name a source the writer found — `⚠️ NEEDS-CITATION: PMID <id>`, or `: DOI <id>`, or
`: URL <…>` — and `sources-seen.md` beside the draft lists every page it read. **A suggestion is a
lead, not a citation**: search the sentence as you would any other, read the suggested source, and
cite it only if it supports the sentence. Delete the whole marker, suffix included, once the
sentence has its key. Never transcribe metadata from a marker or from `sources-seen.md`, and never
edit `sources-seen.md`.

Do **not** cite the author's own new results (this paper's data, figures and analyses), common
knowledge, or the author's own reasoning. If a sentence mixes new results with prior findings, cite
only the prior part.

## 2. Search, in this order

1. **PubMed**: always search here first.
2. **Semantic Scholar / OpenAlex**: if PubMed gives nothing adequate.
3. **Consensus, SciSpace, Elicit**: only if they are connected in this session.
4. **Browser (Scopus or Google Scholar)**: last resort, only for a key reference not found above.

Browser rules: at most **10 searches per session** (count them), 20–30 seconds between them, and if a
CAPTCHA appears, **stop and ask the user** — never try to solve or bypass it.

Build queries from the claim's key concepts (drug, target, condition, outcome, design); use MeSH
terms in PubMed where they fit.

## 3. Choose the reference

Prefer, in this order:

1. **Primary research** over reviews. Cite a review only for a broad background statement.
2. **RCTs and meta-analyses** for clinical claims (efficacy, safety, dosing, outcomes).
3. **Recent work** (last 10 years), unless citing the foundational or original paper.
4. **Peer-reviewed journal articles** over preprints. Cite a preprint only if no published version exists, and say so in the log.

Never use a retracted paper (check PubMed's "Retracted Publication" tag and the publisher page), a
paper in a predatory journal, or any paper you have not checked actually supports the claim.

Read at least the abstract. Read the full text when the claim depends on a specific number, method or subgroup.

## 4. Metadata

Take **all** metadata from PubMed or Crossref, never from memory:
authors, title, journal, journal abbreviation, year, volume, issue, pages, DOI, PMID.

- If PubMed and Crossref disagree, prefer the publisher/Crossref record for DOI and pages, PubMed for PMID.
- If a field is missing in both sources, leave it out. Do not guess it.
- **Never invent a reference.** If you cannot retrieve a record, the reference does not exist for this task.

## 5. Insert and store

In-text marker: `[@Key]`, where `Key = FirstAuthorLastName + Year`.

- Strip accents and spaces from the surname: `Müller` → `Muller`, `van der Berg` → `vanderBerg`.
- If two works share a key, add `a`, `b`, … in order of first appearance: `Smith2021a`, `Smith2021b`.
- Several citations for one claim: `[@Smith2021a; @Lee2019]`.
- Place the marker before the sentence's final punctuation.
- Reuse the existing key if the work is already in `references.bib`.

Add a BibTeX entry to `references.bib`:

```bibtex
@article{Smith2021a,
  author  = {Smith, John A. and Lee, Min-Jung and Patel, Ravi},
  title   = {Title exactly as in PubMed},
  journal = {Journal Name},
  shortjournal = {J Name},
  year    = {2021},
  volume  = {12},
  number  = {3},
  pages   = {101--110},
  doi     = {10.xxxx/xxxxx},
  pmid    = {12345678}
}
```

`shortjournal` is the NLM abbreviation (PubMed's ISO abbreviation, e.g. `N Engl J Med`); numbered styles such as Vancouver print it instead of the full name.
List all authors. Use the entry type that fits (`@article`, `@book`, `@incollection`, `@misc` for preprints).

## 6. Log every citation

Append one row per citation to `citation-log.md`:

```markdown
| Sentence | Key | DOI / PMID | Why it supports the claim | Source checked |
|---|---|---|---|---|
| "Drug X reduced HbA1c by 0.8%…" | Smith2021a | 10.xxxx/xxxxx / 12345678 | RCT, n=420, primary outcome HbA1c −0.8% vs placebo | Full text |
```

- **Sentence**: quote it (shorten with … if long).
- **Why it supports the claim**: one line, specific: design, population, result.
- **Source checked**: `Abstract` or `Full text`.

## 7. When nothing adequate is found

Try at least 3 distinct searches (different terms or databases). If none gives an adequate reference:

1. Mark the sentence in the draft with `⚠️ NO-SOURCE`.
2. Tell the user which sentence it is and what you searched.
3. Suggest rewording the claim to match what the evidence supports, or removing it.

Never weaken this rule by citing a loosely related paper.

## 8. Formatting

Do **not** hand-format references into any journal style. Keep only `[@Key]` markers and BibTeX
entries; use the Word export procedure in `workflows/codex.md` for journal styles.

## Finish

Report to the user: claims found and citations added; every `⚠️ NO-SOURCE` sentence; any preprints
used and any claim supported only by an abstract; and browser searches used (out of 10).

## Codex entry point

When invoked directly, read workflows/codex.md at the plugin root and follow its Word export procedure. For a full audit the parent runs sw.py verify first. A scoped audit checks only the specified sentences and skips the metadata command. Use sw_citation_finder
for sourcing and sw_citation_verifier for independent auditing. Follow the scope requested.
When acting as a child, perform only your assigned stage and do not delegate.
