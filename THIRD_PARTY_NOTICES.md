# Third-party notices

Smart Writer itself is MIT-licensed (see `LICENSE`). This file covers material in the repository
that other people wrote, and material the plugin relies on at run time. Every licence below was read
from the file or the publisher's own page, not assumed.

---

## 1. CSL citation styles — CC BY-SA 3.0

Four Citation Style Language files are bundled under
`skills/citations/references/csl/`. They come from the Citation Style Language project's style
repository, <https://github.com/citation-style-language/styles>, and each one carries this notice in
its own `<rights>` element:

> This work is licensed under a Creative Commons Attribution-ShareAlike 3.0 License

Licence: **CC BY-SA 3.0**, <https://creativecommons.org/licenses/by-sa/3.0/>. Contributors as named
in each file's `<info>` block:

| File | Style | Contributors named in the file |
|---|---|---|
| `vancouver.csl` | NLM/Vancouver: Citing Medicine 2nd edition (citation-sequence) | Michael Berkowitz, Andrew Dunning, Petr Hlustik, Sebastian Karcher, Charles Parnot, Sean Takats |
| `apa.csl` | APA Style 7th edition | Brenton M. Wiernik, Andrew Dunning, Jay Pfaffman |
| `american-medical-association.csl` | AMA Manual of Style 11th edition | Julian Onions, Christian Pietsch, Daniel W. Chan, Patrick O'Brien, Andrew Dunning |
| `elsevier-harvard.csl` | Elsevier (author-date/Harvard, with titles) | David Kaplan, Simon Kornblith, Bruce D'Arcus, Curtis M. Humphrey, Richard Karnesky, Sebastian Karcher |

**Note on the file name.** `vancouver.csl` is the upstream style whose id is
`http://www.zotero.org/styles/nlm-citation-sequence`. The style was renamed upstream; it is kept
here under the name `vancouver.csl` because that is what people ask for and what the plugin's
documentation refers to. Its contents are unmodified.

**What CC BY-SA 3.0 means for you.** These four files are share-alike, unlike the MIT licence on the
rest of this repository. You may redistribute them, but if you modify one and distribute the result,
that modified file must stay under CC BY-SA 3.0 and keep its attribution. The MIT licence on Smart
Writer does not and cannot relicense them. Nothing here changes the licence of your own manuscripts
or of the output the plugin produces.

---

## 2. ARRIVE 2.0 guidelines

`skills/academic-writing/references/arrive-2.md` is a checklist built around the ARRIVE 2.0 item
numbers and item names, which were read from <https://arriveguidelines.org/arrive-guidelines>. The
explanatory bullets under each item in that file are **Smart Writer's own wording**, not the
guidelines' text, and the file says so in its own header.

The guidelines were published as:

> Percie du Sert N, Hurst V, Ahluwalia A, Alam S, Avey MT, Baker M, et al. (2020). The ARRIVE
> guidelines 2.0: Updated guidelines for reporting animal research. *PLoS Biology* 18(7): e3000410.
> <https://doi.org/10.1371/journal.pbio.3000410>

with a companion paper:

> Percie du Sert N, Ahluwalia A, Alam S, Avey MT, Baker M, Browne WJ, et al. (2020). Reporting
> animal research: Explanation and elaboration for the ARRIVE guidelines 2.0. *PLoS Biology* 18(7):
> e3000411. <https://doi.org/10.1371/journal.pbio.3000411>

**Licence of the publications: CC0 1.0 Universal** (public domain dedication),
<https://creativecommons.org/publicdomain/zero/1.0/>. Both article pages carry the same statement,
that the work is free of all copyright and made available under the CC0 public domain dedication.

**A discrepancy worth recording.** `arriveguidelines.org` describes the Explanation and Elaboration
paper as having been published "under a CC-BY license". The PLOS Biology article pages themselves
say CC0. The article page is the primary source, so CC0 is what this notice states. If you need to
rely on the licence for anything consequential, check the article page yourself rather than taking
either this file's or the website's word for it.

**The ARRIVE website's own materials** — the checklists, the About page, the per-item explanation
pages — carry **no stated licence**. The site footer reads "© 2026 NC3Rs" and links to NC3Rs terms
and conditions, which were not reviewed for this notice. No checklist PDF or page text from the
website is copied into this repository, and the guidelines' authors state no required form of
attribution for reuse.

---

## 3. The humanizer skill's pattern list — MIT

`skills/humanizer/SKILL.md` adapts its list of AI-writing patterns and several of its Before/After
examples from **blader/humanizer v5.0.2**, <https://github.com/blader/humanizer>, and says so in
its own header and its Sources section. The rules on protecting numbers, citations and quotations,
the scientific-writing changes and the output modes are this project's own.

That repository's `LICENSE` file, read from the repository itself, is the MIT licence with this
notice:

> MIT License
>
> Copyright (c) 2025 Siqi Chen
>
> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
> copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

blader/humanizer in turn names Wikipedia's "Signs of AI writing" page as its source. The skill
links to that page; no text from it is copied here.

---

## 4. Services used at run time, not bundled

The scripts call these APIs. Nothing from them is redistributed here, and no API key is used, but
each has its own terms and rate limits that you are responsible for respecting:

- **NCBI E-utilities** (PubMed, PMC) — <https://www.ncbi.nlm.nih.gov/home/about/policies/>
- **Crossref REST API** — <https://www.crossref.org/documentation/retrieve-metadata/rest-api/>
- **Europe PMC REST** — <https://europepmc.org/>
- **doi.org** resolution

The scripts identify themselves as `smart-writer-plugin/0.6.2` and pace their requests. Setting
`SMART_WRITER_EMAIL` adds a contact address so NCBI and Crossref can warn you before rate-limiting;
nothing is sent unless you set it.

**Pandoc** is required by `format_refs.py` and is **not bundled**. Install it yourself from
<https://pandoc.org>; it is GPL-licensed and is invoked as an external program.

---

## 5. The icon

`assets/icon.png` is supplied by this repository's author as part of the project and is covered by
the MIT licence in `LICENSE`.
