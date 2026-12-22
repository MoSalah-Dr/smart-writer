# Discussion guide

What a preclinical pharmacology Discussion may claim, and how to word it. Read this with
`section-moves.md`, which gives the moves of every section, and `narrative-craft.md`, which gives
the paragraph craft and worked before/after examples. Where any of the three touches the same
ground, **this file is the one to follow for the Discussion**; the hard rules in `agents/sw_writer.toml`
and their stated order outrank all three.

The shape is an inverted funnel: the narrow answer first, then outward to the literature, the
mechanism, the implications, and only then what the study could not do.

## Start from the study

A Discussion is about what this study did and found, and every paragraph can be traced to it. Before
a word of prose, the `writer` builds `study-ledger.md` from the Methods, the Results and the notes
(hard rule 11 in `agents/sw_writer.toml`), and the `reviewer` checks the Discussion against it.

- **The design comes from the Methods and from nowhere else**: route, dose, schedule, duration,
  species, strain, sex, model, n and every assay, for each agent separately — the agent that induces
  the model and the agent under test rarely share a route. A paper you cite has a design of its own,
  described only as that paper's, in a sentence that says whose it is.
- **Each paragraph names its finding in its first sentence**, in words, and then explains it,
  compares it with prior work, or says what limits it.
- **Something this study did not measure is not a topic.** It appears only as a limit on a named
  finding, or as the experiment that would test it. A mechanism the literature favours but the
  Findings do not contain is the commonest way a Discussion drifts.
- **Literature compares or explains.** It is never the paragraph's subject, and background belongs
  to the Introduction.
- **Every key finding is discussed**, the primary outcome above all. A finding left out needs a
  reason, and the writer gives it in its report.
- **The author's brief wins on structure.** If the author asks for a paragraph that is not anchored
  to a finding, the writer writes it, lists it in the ledger under "Written to the author's brief",
  and says so in its report. The brief changes the structure and nothing else: the design still
  comes from the ledger, a web fact still carries its marker, and nothing unmeasured is presented as
  a finding.

## The shape

| Position | Content |
|---|---|
| P1 | The answer to the question the Introduction ended on. The principal finding, in words, no numbers |
| P2–P4 | One finding or theme per paragraph, most important first: interpretation, comparison with prior work, a reason for any disagreement, mechanism hedged to the evidence |
| P5 | Implications and translational relevance, kept inside the species and the model |
| Second to last | Strengths and limitations, each with its likely direction of bias and what would resolve it |
| Last | Conclusion, one or two sentences, plus the single most important next experiment |

Limitations sit **second to last, after the implications**. The guides disagree here: some put
strengths and weaknesses second, most put them late. This file follows the majority, and so does
most pharmacology practice. `section-moves.md` moves 5 to 7 are this order.

## 1. The opening paragraph answers a question

The first sentence is a declarative answer to the question the Introduction ended on, in the same
key terms that question used. Not a summary of what was done, and not a recital of results.

- **No statistics in P1**: no P values, no mean ± SEM, no group sizes, no methods detail.
- **Do not open with "We investigated…" or "In this study we examined…"**. The study's existence is
  not news by the time a reader reaches the Discussion.
- **Say whether the hypothesis was supported.** A Discussion that never commits leaves the reader
  to score the paper themselves.
- **The headline is the primary outcome**, and in a hypothesis-testing study the interpretation is
  restricted to it. The test is simply whether the opening leads on the declared primary outcome:
  an opening built on secondary measures fails it even where the primary outcome was significant,
  and an opening that does not mention the primary outcome at all fails it worst of any. Leading
  with a significant secondary biomarker while the primary endpoint was **null** is the version
  reviewers name as spin, but it is the extreme case of the rule, not the whole of it. Drawing the
  paper's verdict from a secondary measure is the single most common way a Discussion overclaims.
- A brief statement of the main qualitative findings belongs here. The numbers behind them do not.

## 2. Comparison with prior work

Balanced, not self-serving. The paragraph that only cites agreement is the one a reviewer checks
first.

- **Cite the studies that disagree, and the null ones**, not only those that corroborate the result
  or those that reported a significant finding. Anchor on a systematic review where one exists.
- **For each disagreement, name it and give a concrete methodological reason.** "Some studies have
  reported different results" is not a comparison. In pharmacology the reason is nearly always in
  this list: species and strain; sex and age; how the model was induced (agent, dose, regimen);
  test-compound dose, route, formulation and duration; timing of treatment relative to disease
  onset; sampling time point; assay platform.
- **When the reason is a difference in design, say it from both sides**: this study's value from
  the Methods, the other paper's value as that paper's. A cited paper's route, dose or species set
  straight after this study's results, with no sign that it changed hands, reads as a claim about
  this study. Where two papers would serve, prefer the one whose design matches yours.
- A discrepancy is not an accusation. It may be assay sensitivity or a difference between the
  animals used. **Do not criticise other studies**; contrast them.
- **Rebut at least one alternative explanation** of the main finding, so the reader can see the
  interpretation offered is the most plausible one available rather than the only one considered.
- Discuss the most relevant papers. A Discussion is not a literature review.
- Any fact about another study — its dose, its model, its result — comes from the source through the
  citation layer, never from memory. Mark it `⚠️ NEEDS-CITATION` and let the `citation-finder` work.

`narrative-craft.md` section 7 has a worked before/after for this paragraph.

## 3. Mechanism: the manipulation gate

**A causal mechanism may be claimed only where it was manipulated** — an antagonist, a knockout or
knockdown, a selective tool compound. Without that, "X acts through Y", "X exerts its effect by
inhibiting Y" and "Y mediates the effect of X" are not available, however plausible the pathway and
however many markers moved. Causal language is the most frequent form of spin in the literature.

**The gate forbids the causal claim, not the discussion.** A marker that was measured but not
manipulated is still discussed, and should be: say what was measured, what the mechanism would
predict, and what was not tested. The wording the evidence supports is *consistent with*, *fits*,
*may involve*, *points to a contribution from*. A correlation between two markers across animals is
an **association**; say so, and say that it does not show mediation.

Everything beyond the data is marked as speculation in the sentence itself — "one possible
explanation is", "we speculate that" — not left for the reader to infer. An unmarked speculation
reads as a finding.

**The gate is not a reason to say nothing about mechanism.** A Discussion with no mechanism
paragraph has dropped one of its moves. Where the markers were measured, discuss them; where the
pathway was not manipulated, say that, and name the experiment that would test it. A marker that was
**not measured** is not discussed as a finding at all: it is a limit on a named finding, or the next
experiment.

Once the claim is inside the gate, `section-moves.md`'s hedging ladder sets how strongly to word it.
The ladder ranks wording by evidence strength; the gate decides whether a causal rung is on the
table at all. A claim that fails the gate cannot be rescued by a weaker rung of causal wording:
"X may act through Y" is still a causal claim about an unmanipulated pathway. Move it to
*consistent with* instead.

## 4. The statistics a Discussion may rest on

- **One significance threshold**, fixed in the Methods and not varied afterwards. Never
  "approached significance", "marginally significant" or "a trend toward significance" for a P value
  above it. The threshold either was met or was not.
- **Statistical significance and biological significance are different claims.** Keep them
  separate, and never let a P value stand in for an effect size: it says nothing about how large
  the effect is.
- **A non-significant result is reported as what it is**: no statistically significant difference,
  with the difference and its confidence interval, plus whether the endpoint was powered. Never
  "had no effect", and never a type 2 error asserted without an argument — group sizes are powered
  for the primary variable, so a null secondary result needs that argument made explicitly.
- **Secondary, post hoc and small-group findings are exploratory.** Groups below five animals are
  labelled exploratory or preliminary and are not analysed statistically. Exploratory results are
  never described as conclusive and never carry the conclusion.
- **Say which experiments were preplanned hypothesis tests and which were exploratory.**
- **Prefer effect sizes with confidence intervals to bare P values** when weighing a finding. Use P
  values sparingly.

## 5. Translation: name the species, state the bridge

Projecting an animal result onto humans is a named, measured failure, and it starts with the
authors' own framing before it reaches a press release.

- **Every translational sentence names the species, strain, sex and model** — "in male rats with
  induced X", never "in X disease".
- **Hypothesis verbs only**: *suggests*, *supports further evaluation of*. Not "demonstrates
  efficacy in patients", and no clinical recommendation from rodent data.
- **State the conditions under which the effect was seen** (dose range, timing, model) and the
  factors likely to moderate it.
- **State what is still needed before translation**: a second model or species, both sexes,
  independent replication, a PK/PD bridge, a systematic review. Benefit from a single laboratory in
  a single model or species is not sufficient on its own.
- **A human equivalent dose is an approximate body-surface-area conversion designed to pick a safe
  starting dose**, not evidence that a rat dose is clinically relevant. It is not supported for
  topical, nasal, subcutaneous or intramuscular routes, or for large proteins. Comparing measured
  exposure (AUC, Cmax) with human exposure is the stronger argument. If no exposure was measured,
  that is a limitation, not a gap to fill with a conversion factor.
- **The title and abstract may claim no more than the Discussion does.**

## 6. Limitations

Specific, directional, and paired with a fix. Each limitation says **which way it likely biases the
result and what study would resolve it**. "Small sample size; only males" tells a reader nothing.
Do not apologise, and where a limitation leaves the main conclusion standing, say so and why.

| Check | What to write |
|---|---|
| Model validity | Which parts of the human disease the model reproduces and which it does not; model-specific confounders, such as an inducing agent's own organ toxicity affecting the biomarkers, or spontaneous recovery |
| Sex, age, comorbidity | Single sex, young healthy animals: justify it, and state the limit on generalisation |
| Dose and dose–response | A single dose gives no potency or efficacy curve |
| Route and formulation | How they differ from the intended clinical route |
| PK and exposure | No plasma exposure, so effects cannot be tied to a concentration |
| Timing | A single time point; treatment started earlier than it would be in the clinic |
| Sample size and power | The primary endpoint was powered; the secondary endpoints may not be |
| Randomisation, blinding, exclusions | What was and was not done, and the likely direction of the bias |
| Tool-compound selectivity | Off-target activity at the concentrations used |
| Imprecision | The width of the interval on the key effect |

Reviewers look for these because they are so often missing: in one survey of animal studies only
about one in eight reported random allocation, and none of those examined in detail said how the
sample size was chosen. A single-sex design needs a stated justification.

`narrative-craft.md` section 7 has a worked before/after turning a ritual limitations paragraph into
this.

## 7. Future work, and the conclusion

**Name the experiment.** "Further studies are needed" and "warrants further investigation" say
nothing about which study would settle what. A good next step is specific: a dose–response study, a
female cohort, exposure measurement, an antagonist or knockout test of the proposed mechanism,
replication in a second model.

`narrative-craft.md` puts this as: the next experiment is named in the closing paragraph or not at
all. That stands. `style_lint.py` allows the first two closings that call for more work before it
starts reporting them — that allowance exists because the linter cannot tell a named experiment from
a generic plea, **not** as permission to use two generic ones.

The conclusion is one or two sentences, and adds no point the body has not made:

1. The answer, in the present tense, with no statistics.
2. The implication, hedged to the model and the species.
3. Optionally, the single most important next experiment.

Where the journal has a separate Conclusions heading, the take-home message goes there rather than
at the end of the Discussion.

## What a Discussion leaves out

- Results, Methods or Introduction repeated in detail; the abstract rewritten.
- Any result or argument not already given in the Results. Only findings reported there are
  discussed.
- Inflated importance or generalisability — selling the paper.
- Priority claims: "for the first time", "the first study to show". They inflate the apparent worth
  of the work and invite a reviewer to go looking for the earlier paper. `style_lint.py` flags the
  common forms.
- Unmarked speculation, tangents, and preaching.
- An exhaustive literature review, and criticism of other studies.
- Apologies, and silence about results that did not fit.

## Where this file sits with the other three

Four places where this file and the existing guidance meet, so nothing is said twice and nothing
contradicts:

- **Paragraph order.** This file holds it. `section-moves.md` moves 5 to 7 and
  `narrative-craft.md`'s Discussion moves were changed to match: implications, then limitations
  second to last, then the conclusion with a named next experiment.
- **The opening.** `section-moves.md` says principal finding first, in words rather than numbers.
  That stands; section 1 above adds the four rules it does not carry — the Introduction's own key
  terms, the hypothesis verdict, no "We investigated", and the primary outcome as the headline.
- **Generic endings.** `narrative-craft.md` says the next experiment is named in the closing
  paragraph or not at all, which is stricter than the linter and stays as written. Section 7 above
  says what a named next step looks like.
- **Mechanism.** `section-moves.md`'s hedging ladder decides how strongly to word an available
  claim. The gate in section 3 decides whether a causal claim is available at all. Both files point
  at each other, and `narrative-craft.md`'s NF-κB before/after is the gate worked through.

## Not confirmed

These were not established by the research behind this file, and are **not** rules. Check the source
before relying on any of them.

- **No journal ban on "trend toward significance" was found in the sources checked.** Avoiding the
  phrase follows from the fixed-threshold rule and the preference for effect sizes, which is why it
  is in section 4; but no reviewed editorial states the ban in those words. The paper usually cited
  for it (Wood et al., *BMJ* 2014;348:g2215) was not retrieved.
- **Length and tense.** One guide suggests 1000–1500 words, six or seven paragraphs, and no
  paragraph over 200 words, and one recommends present tense and mostly active voice for the
  answer. Only one source each. A journal's own limit overrides them.
- **Journal specifics not fetched**: the current British Journal of Pharmacology nomenclature and
  GtoPdb hyperlinking requirement; the current author instructions for the *Journal of Pharmacology
  and Experimental Therapeutics* and the *European Journal of Pharmacology*.
- **ARRIVE item 16 wording** (adverse events in the Results rather than the Discussion).
- **The face/construct/predictive validity framework** for animal models: no primary source.
- **Tool-compound selectivity guidance**: no verified source for how to word the limitation.
- **Verbatim ICMJE text could not be retrieved.** Everything this file takes from ICMJE is a
  paraphrase and must never be printed in quotation marks.
- The often-repeated figure of about 1,000 neuroprotective treatments effective in animal stroke
  models was not confirmed; the retrieved text supports about 500.

## Sources

Each line says what this file takes from the source. Unlike `narrative-craft.md`, **none of the
wording here was compared character by character with the originals**: the rules were drawn from
fetched text and are stated in this file's own words. Check any sentence against the source before
printing it as a quotation.

- **Percie du Sert N, et al.** The ARRIVE guidelines 2.0. *PLoS Biol* 2020;18(7):e3000410;
  explanation and elaboration e3000411. https://arriveguidelines.org
  Item 17a: interpret against objectives, hypotheses, theory and the literature; no selective
  citation of corroborating or significant studies; restrict interpretation to the primary outcome
  in hypothesis-testing studies; exploratory results are not conclusive. Item 17b: limitations
  covering bias, the animal model and imprecision. Item 18: generalisability to other species and
  conditions, relevance to human biology, and the further research translation would need.
- **Curtis MJ, et al.** Experimental design and analysis and their reporting. *Br J Pharmacol*
  2015;172(14):3461-3471 (https://pmc.ncbi.nlm.nih.gov/articles/PMC4507152/), and the 2018 update,
  2018;175(7):987-993 (https://pmc.ncbi.nlm.nih.gov/articles/PMC5843711/), which replaces it.
  One threshold, fixed in the Methods; statistical and biological significance are different; a P
  value says nothing about effect size; groups below five are exploratory and not analysed; a null
  secondary result needs a power argument.
- **Michel MC, Murphy TJ, Motulsky HJ.** New author guidelines for displaying data and reporting
  data analysis and statistical methods in experimental biology. ASPET journals.
  https://www.pubmed.gov/31884418/
  Separate preplanned from exploratory work; use P values sparingly; prefer differences or ratios
  with confidence intervals.
- **Annesley TM.** The discussion section: your closing argument. *Clin Chem* 2010;56(11):1671-1674.
  https://academic.oup.com/clinchem/article/56/11/1671/5622326
  The inverted funnel; restate the Introduction's question and answer it; a one-to-two-sentence
  take-home message; "further work is needed" as a weak ending; explaining why a limitation leaves
  the conclusion standing.
- **Ghasemi A, et al.** The principles of biomedical scientific writing: Discussion.
  *Int J Endocrinol Metab* 2019;17(3):e95415. https://pmc.ncbi.nlm.nih.gov/articles/PMC6679622
  Narrow-to-broad shape; the first paragraph answers the Introduction's questions; limitations in
  the penultimate paragraph; a discrepancy is not necessarily an error; discuss only the most
  relevant papers; avoid generic calls for further research; no new findings; no priority claims.
- **Hess DR.** How to write an effective discussion. *Respir Care* 2004;49(10):1238-1241.
  https://www.math.ualberta.ca/~thillen/winter13/Hess-discussion.pdf
  A direct declarative opening without data or design detail; identify speculation as speculation;
  do not criticise other studies; name your own limitations before a reviewer does; the take-home
  message belongs in the conclusions.
- **Docherty M, Smith R.** The case for structuring the discussion of scientific papers. *BMJ*
  1999;318(7193):1224-1225. https://pmc.ncbi.nlm.nih.gov/articles/PMC1115625/
  The five-part structure; the Discussion as the weakest part of the paper; the warning that
  speculative sections run away with their authors.
- **Mensh B, Kording K.** Ten simple rules for structuring papers. *PLOS Comput Biol*
  2017;13(9):e1005619. https://doi.org/10.1371/journal.pcbi.1005619
  How the gap was filled, the limits of the interpretation, and the relevance to the field; each
  later paragraph opening on a strength or weakness tied to the literature. Also a source for
  `narrative-craft.md`.
- **Boutron I, Ravaud P.** Misrepresentation and distortion of research in biomedical literature.
  *PNAS* 2018;115(11):2613-2619. https://pmc.ncbi.nlm.nih.gov/articles/5856510
  Spin as reporting that does not faithfully reflect the findings; causal language as its most
  frequent form; projecting an animal result onto human application as a form of extrapolation.
- **Sumner P, et al.** The association between exaggeration in health-related science news and
  academic press releases. *BMJ* 2014;349:g7015. https://pmc.ncbi.nlm.nih.gov/articles/PMC4262123
  Exaggerated inference to humans in about a third of press releases, and the much higher odds of
  the news exaggerating when the release did.
- **van der Worp HB, et al.** Can animal models of disease reliably inform human studies?
  *PLoS Med* 2010;7(3):e1000245. https://pmc.ncbi.nlm.nih.gov/articles/2846855
  External validity driven by disease-specific factors; animals almost invariably young and rarely
  female; treatment started far earlier than in the clinic; evidence from a single laboratory,
  model or species is not sufficient.
- **Kilkenny C, et al.** Survey of the quality of experimental design, statistical analysis and
  reporting of research using animals. *PLoS ONE* 2009;4(11):e7824.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC2779358
  How rarely random allocation is reported, and how rarely a sample size is justified.
- **Bordage G.** Reasons reviewers reject and accept manuscripts. *Acad Med* 2001;76(9):889-896.
  Overinterpretation of the results as the second most common negative reviewer comment, and one of
  the faults that can still be fixed. The analysis was of medical-education manuscripts, so the
  ranking is indicative for pharmacology rather than measured in it.
- **FDA.** Estimating the Maximum Safe Starting Dose in Initial Clinical Trials for Therapeutics in
  Adult Healthy Volunteers, 2005. https://fda.gov/media/72309/download —
  **Nair AB, Jacob S.** A simple practice guide for dose conversion between animals and human.
  *J Basic Clin Pharm* 2016;7(2):27-31. https://pmc.ncbi.nlm.nih.gov/articles/4804402
  The body-surface-area method's safety purpose; the rat-to-human factor; the routes and large
  proteins it does not cover.
- **NIH.** Consideration of Sex as a Biological Variable, NOT-OD-15-102.
  https://grants.nih.gov/grants/guide/notice-files/not-od-15-102.html
  Sex factored into design, analysis and reporting for vertebrate animal work; strong justification
  needed for a single-sex design.
- **ICMJE.** Recommendations, Preparing for Submission.
  https://www.icmje.org/recommendations/browse/manuscript-preparation/preparing-for-submission.html
  New and important aspects; a brief summary of the main findings; mechanisms; comparison;
  limitations; implications; no priority claims; conclusions linked to the aims. **Paraphrase only**
  — see "Not confirmed".
- **PLOS.** How to write effective discussions and conclusions.
  https://explore.plos.org/author-resources/how-to-write-effective-discussions-and-conclusions
  State whether the results support the hypothesis; "we investigated" does not belong in the
  Discussion; name the next steps; do not apologise.
