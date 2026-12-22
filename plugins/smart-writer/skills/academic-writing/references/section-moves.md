# Section moves

Skeletons for each section of a biomedical or pharmacology manuscript. Each numbered move is one
sentence or short group of sentences, in this order. Omit a move only when the study has nothing to
put in it — never pad one.

Read this with `../SKILL.md`; the hard rules and markers there apply to everything here.

## Title

1. The finding, or the question, with the model or population and the intervention.
2. Nothing else: no abbreviations, no "A study of", no "Novel".

Pattern: `<intervention> <effect> <outcome> in <population/model>`.

## Abstract

Self-contained, no citations, no abbreviation that is not expanded here.

1. **Background**: why this question, in one or two sentences.
2. **Aim**: what this study set out to do.
3. **Methods**: design, population or model with n, intervention with dose and route, primary
   outcome, main analysis.
4. **Results**: the primary outcome **with its numbers** — effect, dispersion or interval, p; then
   at most two secondary findings.
5. **Conclusion**: one sentence, claiming no more than the result, and no "further research is
   needed" unless the journal asks for it.

## Introduction

Three moves, broad to specific. Usually three or four paragraphs, rarely more.

While `⚠️` markers are still in the text, expect more paragraphs than that, because a marker governs
the sentence it follows and each marked sentence therefore has to stand alone. **Do not merge marked
sentences to hit the paragraph count.** They collapse on their own once the markers clear, and
merging them first makes it ambiguous which sentence each marker was about.

1. **What is known**: the clinical or biological problem and its importance. Each non-obvious
   statement needs support (`⚠️ NEEDS-CITATION`).
2. **What is known more narrowly**: the prior work this paper builds on, and what it established.
3. **The gap**: what is missing, contradictory or untested. State it as a gap, not as other
   authors' failure.
4. **This paper**: the aim or hypothesis, in the last paragraph. Name the model, the intervention
   and the main outcome. Do not give results here unless the journal's style demands it, and never
   pre-empt the discussion.

## Methods

Enough that a competent reader could repeat the work. Past tense. Subheadings in the journal's
order; the list below is the usual one.

1. **Design and ethics**: design, setting, dates; ethics committee and approval number
   (`⚠️ AUTHOR-INPUT` if not given); for trials, the registration number.
2. **Animals or participants**: species, strain, sex, age or weight, source; or inclusion and
   exclusion criteria. n per group, and how group size was decided.
3. **Housing and husbandry** (animal work): temperature, light cycle, diet, acclimatisation.
4. **Model induction**: agent, dose, route, vehicle, timing, and the criterion that confirmed the
   model (for example the glucose threshold and when it was measured).
5. **Intervention**: drug (INN), dose, route, schedule, duration, vehicle, and the control.
6. **Randomisation and blinding**: method, or state plainly that there was none.
7. **Outcomes**: primary and secondary, each with how and when it was measured.
8. **Assays and equipment**: kit, catalogue number, supplier; instrument and model.
9. **Statistics**: each test and what it was applied to, how distribution was checked, how
   multiplicity was handled, the software and version, and the significance threshold.

## Results

The findings, in the order the methods set them up. No interpretation, no comparison with other
papers, no citations except to a method published elsewhere.

1. **Cohort or animals**: how many entered, how many completed, exclusions and why; baseline
   characteristics.
2. **Primary outcome**: the comparison, with effect size, dispersion or confidence interval, n and
   exact p.
3. **Secondary outcomes**, in the methods' order.
4. **Safety, adverse events or mortality**, where applicable.
5. Point to each figure and table exactly once, and do not repeat in prose what a table already
   gives — state what it shows.

## Discussion

1. **Principal finding**, one sentence, in words rather than numbers.
2. **What it means**: the interpretation, kept within what was measured.
3. **Prior work**: how this agrees or disagrees, and a reason for any disagreement
   (model, dose, duration, population, assay).
4. **Mechanism**: what plausibly explains the finding, hedged to match the evidence. A *causal*
   mechanism needs an experiment that manipulated it — see the gate in `discussion-guide.md`.
5. **Implications**: clinical or experimental, without promising practice change from one study.
6. **Limitations**, second to last (often its own paragraph or section; see below).
7. **Conclusion**: one or two sentences claiming no more than the results, plus the next experiment
   by name.

For a pharmacology Discussion, `discussion-guide.md` carries the detail: what the opening may and
may not contain, how to compare with prior work, the manipulation gate on mechanism, the statistics
a Discussion may rest on, translational wording, and limitations with a direction of bias. Read it
before drafting or reviewing one.

## Limitations

Specific, owned, and consequential — what it means for the reader's confidence, not an apology.

1. The model's distance from the human condition.
2. Sample size and what it could not detect.
3. Duration, and what a longer study might have shown.
4. What was not measured, and why that matters.
5. Any single-centre, single-sex, single-strain or single-dose restriction.
6. Technical limits: assay sensitivity, unblinded assessment, missing data and how it was handled.

## Hedging ladder

Pick the weakest rung the evidence supports, and use one hedge per claim.

| Rung | Use when |
|---|---|
| `X increases Y` | Direct, replicated measurement in this study's own data |
| `X increased Y in <model>` | This study's result, stated with its scope |
| `X appears to increase Y` | Consistent but indirect, or a single experiment |
| `X may increase Y` | Plausible, supported by related work |
| `X might increase Y` | Hypothesis, mechanism not shown here |
| `whether X increases Y is unclear` | Conflicting or absent evidence |

Never stack them (`may possibly suggest`), and never promote a rung in the abstract or conclusion
above the one the results section uses.

The ladder sets how strongly a claim is put. It does not license a gentler description of the
numbers: a treated group that is still short of control is reported as short of control, with the
gap, not as having reached it, and not as having nearly reached it where the gap is large.
`agents/sw_writer.toml` states this as a hard rule.

The ladder also does not decide whether a claim is available at all. A causal mechanism that was
never manipulated is off the ladder entirely, at every rung: see the gate in `discussion-guide.md`.

## Reporting guideline, by design

Name the guideline in the methods and follow its checklist.

| Design | Guideline |
|---|---|
| Animal experiment | ARRIVE 2.0 |
| Randomised trial | CONSORT (+ extensions) |
| Trial protocol | SPIRIT |
| Observational (cohort, case-control, cross-sectional) | STROBE |
| Systematic review or meta-analysis | PRISMA |
| Diagnostic accuracy | STARD |
| Case report | CARE |
| Prediction model | TRIPOD |
| Preclinical in vitro | no single standard; report passage number, replicates and whether
  replicates were biological or technical |

## Numbers: common faults

- A percentage without the denominator.
- Mean ± SD for skewed data; use median (IQR).
- `p = 0.000`, or `p = NS` with no value.
- Precision beyond the measurement (`0.8333%`).
- A different n in the text than in the figure legend.
- An effect reported only as "significant", with no size.
- Units changed between sections (mg/kg in methods, mg in results).
