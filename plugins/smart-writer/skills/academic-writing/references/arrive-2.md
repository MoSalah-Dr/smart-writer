# ARRIVE 2.0 checklist

ARRIVE 2.0 is the reporting standard for manuscripts describing animal research. The guidelines
call the first ten items the **Essential 10** — "the basic minimum that must be included in any
manuscript describing animal research" — and items 11 to 21 the **Recommended Set**, which adds
context. Reporting both is best practice, and many journals now require the Essential 10.

**Provenance.** The 21 item numbers and names below were read from `arriveguidelines.org` and are
the official ones. The bullets under each item are this plugin's working expansion — what to write
to satisfy the item — not quotations from the guideline. For the authoritative sub-items (1a, 1b,
2a, 2b and so on), read the item pages on that site or the checklist PDFs it links:

- Guidelines and item pages: <https://arriveguidelines.org/arrive-guidelines>
- Author checklists, Essential 10 and full: <https://arriveguidelines.org/resources/author-checklists>

Work through this before submitting any animal study, and name ARRIVE in the methods.

## Essential 10

- [ ] **1. Study design** — the groups, including controls; the experimental unit (an animal, a
      litter, a cage); what was compared with what; how many independent experiments.
- [ ] **2. Sample size** — the exact n per group, the total per experiment and the total used; how
      the size was decided, including any a priori power calculation and its assumptions.
- [ ] **3. Inclusion and exclusion criteria** — criteria set in advance; every exclusion, when it
      happened and why; animals, data points and whole experiments excluded; any criteria for
      excluding an outlier, defined before the data were seen.
- [ ] **4. Randomisation** — whether animals were allocated at random, by what method (not "at
      random" alone), and how confounders such as cage position, order of treatment and time of day
      were handled. If there was no randomisation, say so plainly.
- [ ] **5. Blinding/Masking** — who was blinded and at which stage: allocation, the conduct of the
      experiment, outcome assessment, analysis. If nobody was, say so.
- [ ] **6. Outcome measures** — the primary outcome, defined precisely, and the secondary ones; for
      each, how and when it was measured. If there was no single primary outcome, say that too.
- [ ] **7. Statistical methods** — each test and what it was applied to; the unit of analysis; how
      the assumptions were checked; how multiplicity and missing data were handled; the software
      and version.
- [ ] **8. Experimental animals** — species, strain and substrain, sex, age or developmental stage,
      weight; source, genetic modification and genotype where relevant.
- [ ] **9. Experimental procedures** — what was done to each group, in enough detail to repeat:
      what, how, when, where and why. Drug, dose, route, vehicle, volume, schedule and duration;
      anaesthesia and analgesia with doses; surgical detail; the method of killing.
- [ ] **10. Results** — for each outcome, a summary measure for each group with a measure of
      variability or precision, and the n analysed in each group. Give the effect size with its
      confidence interval, not only a p-value.

## Recommended Set

- [ ] **11. Abstract** — background, objectives, animals used (species, strain, sex, number), the
      key results with numbers, and a conclusion that matches them.
- [ ] **12. Background** — why the work was done, what is known, and the relevance of the model
      chosen to the biology or condition under study.
- [ ] **13. Objectives** — the question or hypothesis, stated clearly.
- [ ] **14. Ethical statement** — the approving authority, the licence or protocol number, and the
      national or institutional guidelines followed.
- [ ] **15. Housing and husbandry** — type of cage and bedding, number per cage, light cycle,
      temperature and humidity, diet and water, enrichment.
- [ ] **16. Animal care and monitoring** — welfare assessments, humane endpoints and who set them,
      adverse events, analgesia, and any animal that died or was removed before the end.
- [ ] **17. Interpretation/scientific implications** — what the results mean in the context of the
      current literature, and the limitations of the model, kept separate from the results.
- [ ] **18. Generalisability/translation** — how far the findings extend to other species, strains,
      sexes or to humans, said honestly rather than optimistically.
- [ ] **19. Protocol registration** — where the protocol or analysis plan was registered, with the
      registry and number; state it if there was none.
- [ ] **20. Data access** — where the data, code and analysis scripts can be found, or why they
      cannot be shared.
- [ ] **21. Declaration of interests** — funders and their role, and any competing interest of any
      author.

## Where each item usually lands

| Section | Items |
|---|---|
| Abstract | 11 |
| Introduction | 12, 13 |
| Methods | 1, 2, 3, 4, 5, 6, 7, 8, 9, 14, 15, 16, 19 |
| Results | 10 (and 3 again, for exclusions) |
| Discussion | 17, 18 |
| Declarations | 20, 21 |

## How to use this with the writer

The `writer` agent cannot know an approval number, a cage density or a power calculation. For every
item the draft does not answer, it leaves `⚠️ AUTHOR-INPUT: <what is missing>` in place rather than
inventing a plausible value — and a plausible value here is a fabricated method. Resolve every one
of those markers before submission.

Items 4 and 5 are the two most often fudged. "Animals were randomly assigned" with no method, and
silence about blinding, are both reported as absent by a careful reviewer. If an experiment was not
randomised or not blinded, the honest sentence is better than the vague one: it costs nothing in
review and misreporting costs the paper.
