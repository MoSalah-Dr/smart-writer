# Narrative craft

A manuscript has to work as an argument and read as a story. The argument is in `section-moves.md`.
This file is the story half: how a paper carries a reader from a problem to an answer, so that the
reader never has to assemble the plot alone.

Read this before drafting or revising a title, an abstract, an Introduction, a Results section or a
Discussion.

Everything here sits under the hard rules in `../SKILL.md`. A story is a way of arranging material
that is true. It is never a licence to add, round up, reorder the data or smooth over a contradiction.
Where a story would need a fact the author has not supplied, the answer is a marker, not a better
sentence. Where a journal's instructions disagree with this file, the journal wins.

**Every example in this file is invented.** Compound A, its colitis study and every value attached
to it do not exist. The examples show shapes; a draft never borrows a word, a number or a finding
from them.

## The rule this file is built around

**In the Results, a paragraph sets up what it will answer, and answers it in its last sentence.**

The Results is where a correct paper most often reads as a lab notebook, and this is the rule that
fixes it. Mensh and Kording state it for that section:

> Each subsequent paragraph in the results section starts with a sentence or two that set up the
> question that the paragraph answers [...]. The middle of the paragraph presents data and logic
> that pertain to the question, and the paragraph ends with a sentence that answers the question.

A reader can then check the paper one paragraph at a time, and can find the paragraph where a
conclusion they doubt was drawn.

Setting up the question does not mean writing one. The opening sentence can name what the previous
result left open, say why the next measurement was needed, or say what a result could tell apart. A
literal question is one way to do that, used only where it reads naturally. The first paragraph of
the Results is different again: it may simply describe the approach.

**Never let the openings become a formula.** The same frame ("We next asked whether", "We next
examined whether") at the head of paragraph after paragraph is the commonest way this rule goes
wrong, and a repeated frame is one of the plainest tells of machine-written prose. Judge an opening
by whether the reader knows what the paragraph is for, not by whether it ends in a question mark.
`style_lint.py` flags a section in which two or more paragraphs open with that frame.

**The other sections use the same parts in a different order.** Mensh and Kording are explicit that
each part of a paper applies context, content and conclusion "a little differently". The difference
that matters most:

- **A Discussion paragraph may lead with its claim, and usually should.** State the point in the
  first sentence, support it, then place it against the literature. Mensh and Kording's Discussion
  paragraph "starts by describing an area of weakness or strength of the paper" and then evaluates
  it against the literature. A Discussion paragraph that saves its point for the last line makes the
  reader weigh the support before knowing what it supports.
- An Introduction paragraph lands on the gap that makes the next paragraph necessary. A Methods
  paragraph follows the order of events. The abstract carries context, content and conclusion at
  once.

The shape at each scale:

| Scale | Structure | From |
|---|---|---|
| Whole paper | context (Introduction), content (Results), conclusion (Discussion) | Mensh and Kording |
| Paragraph | topic first, content in the body, the conclusion to remember last; in the Discussion, the claim may come first | Mensh and Kording |
| Sentence | old information at the front, the new thing to remember at the end | Gopen and Swan |

## 1. Build the spine before the prose

Do not open with the Introduction. It is the hardest section to write and the last to make sense,
because it can only be written once you know what the paper concludes. Montagnes, Montagnes and Yang
call this writing backwards: start from the main conclusions, then Results, Methods, a refined
Discussion, Introduction, Abstract and finally the title. Sanes puts it as one instruction: start
with the answer, and work out what the question should have been.

Before drafting a word of prose, write the spine. No numbers, no citations:

```
Punchline (one sentence, in words):
Question the reader came for (one sentence):
Take-home messages, at most three, in the order they will be told:
  1.
  2.
  3.
The turn (what was thought before, and what this paper shows instead):
Optional: what result would have falsified it (one sentence, only from the author's data):
```

Rules for the spine:

- **One punchline.** Mensh and Kording call it the Rule of One: a paper that argues two things
  convinces of neither. If the notes contain two studies, one of them is a second paper or a
  supplementary figure.
- **No numbers in the punchline.** "Compound A reduced colonic inflammation in DSS colitis" is a
  punchline. "MPO activity fell by 40%" is a result, and it belongs in the Results.
- **At most three take-home messages, and their order is a decision.** The limit is Montagnes and
  colleagues'. Tell the messages in the order that lets each one be understood, which is usually
  not the order the experiments were done in. Sanes: a scientific paper is not an autobiography.
- **The turn is what makes it a story.** A finding with no "what was thought before" has no plot.
  The turn can be small ("whether the fall in inflammation reflected less neutrophil entry or faster
  resolution had not been separated") and it still does the work.
- **If the spine cannot be written, the paper is not ready to be drafted.** Say so, name what is
  missing, and stop. A spine that needs a fact the author has not given becomes `⚠️ AUTHOR-INPUT`,
  never a guess.
- **The spine is a claim like any other.** The data carry the spine, not the other way round. If a
  result does not fit, the spine changes; the result is not moved, softened or dropped to fit it.

Write the spine to `story-spine.md` in the paper folder, then stop: the author approves it before
any prose is written, and argues with it while it is still five lines. Rewriting five lines is
cheap. Rewriting an Introduction is not.

## 2. Story at four scales

The same parts repeat at every size, and the reader feels them as momentum.

| Scale | Opening | Middle | Close |
|---|---|---|---|
| Paper | the field's open problem | what was measured and found | what it means, and what it does not |
| Section | the question this section answers | the evidence | the answer, in one sentence |
| Results paragraph | what it will answer | data and logic | the answer, in the last sentence |
| Discussion paragraph | the claim | the support | how it sits with prior work, or what follows |
| Sentence | old information, what the reader already holds | the working part | the new thing to remember |

Two structural habits carry the shape, both from Mensh and Kording:

- **No zig-zag.** Each subject is dealt with once, in one place. Two related arguments sit next to
  each other, not on either side of an unrelated paragraph. Only the central claim may recur.
- **Parallel form for parallel content.** Three independent reasons get the same syntax, so the
  reader can stop noticing the grammar and read the content. Using the same word twice for the same
  concept is correct; a synonym makes the reader wonder what changed. That holds for the verb as
  much as the noun: one action, measurement or effect keeps one verb, and the field's ordinary verb
  beats a vivid or figurative one. `agents/sw_writer.toml` states this as a hard rule, and a hard rule
  outranks anything here that could be read the other way.

## 3. Sentences: the two positions that do the work

Gopen and Swan's account of why scientific prose fails is still the best available, and it is
mechanical enough to apply sentence by sentence.

- **Topic position (the front).** The reader expects a sentence to be about whatever shows up first,
  and expects that first material to link back to what was just read. Put old information there.
- **Stress position (the end).** The reader naturally emphasises what arrives at the end of a clause
  or sentence. Put the new information there. Never let the stress position fall on something that
  does not deserve emphasis, such as a throwaway qualifier.
- **Subject before verb.** Anything long between them reads as an interruption, and the reader
  discounts it.
- **The verb carries the action.** "A reduction in colonic damage was produced by the
  administration of compound A" hides the action in nouns. "Compound A reduced colonic damage" does
  not.
- **One unit, one point.** A sentence with two viable endings has no ending. If a sentence has more
  candidates for emphasis than it has stress positions, it is too long.

These are reader expectations, not laws. A writer who knows where the stress position is can break
the pattern on purpose. The failure is breaking it by accident, in every sentence, so that nothing
in the paper is emphasised.

## 4. Per-section story moves

`section-moves.md` gives the skeleton of each section. This is the narrative layer on top of it:
what each section is doing for the reader.

### Title

The title is the finding or the question, and it is the spine's punchline compressed. It is read far
more often than the paper, and it is the promise the rest of the paper has to keep.

- Keep the model and the intervention in it: a reader scanning a contents list needs to know whether
  it applies to their system.
- Drop "A study of", "Effects of" and the empty frame. "Effect of X on Y in Z" is a label, not a
  finding. Where the journal allows a sentence-style title, state what happened.
- No abbreviations, no "novel", no claim the results cannot carry.

### Abstract

The abstract is the whole story in miniature, and for most readers it is the only part they read.
Mensh and Kording's rule for it: the first sentence orients the reader in the broader field, the
context then narrows until it lands on the open question, and the content and conclusion follow. As
a working ladder:

1. The field, in a sentence a scientist in another discipline can follow.
2. The narrower background, in two or three sentences, for a reader in a related field.
3. The problem this study addresses, stated plainly.
4. The main result, with the pivot that marks it as this paper's own ("Here we show ...").
5. What it changes relative to what was thought.
6. What it means, without promising more than the data.

Two things about the abstract that trip writers up:

- **What kind of numbers belong in it depends on the journal, and the journal wins.** The *British
  Journal of Pharmacology*, for example, requires four headings and asks for Key Results "without
  quantitative details", yet its own example of an appropriate Key Result still carries an effect
  size ("increased ... by 25%"). What it rules out is the apparatus: means with SEM, n, doses and
  units. Read the instructions and their examples before deciding; do not carry a habit from one
  journal to the next.
- **The abstract must fill the gap the abstract opened.** The commonest abstract fault is not
  length. It is a context that promises one question and a conclusion that answers a different,
  easier one.

### Introduction

The Introduction is a funnel made of gaps, each narrower than the last: a field gap, then a subfield
gap, then the specific thing this paper tests. The reader's job is to agree with each narrowing, and
the reviewer's job is to judge the last one, because that is the claim of importance.

- Every paragraph before the last does the same work: orient, give the knowns, land on the unknown
  that makes the next paragraph necessary.
- The turn ("however", "what has not been separated") is the inciting incident. It should be a real
  gap in the evidence, not a complaint about other authors. A gap is stated about specific studies
  ("those studies did not measure X"), because a bare claim that something has never been done
  cannot be cited and cannot be checked by the citation layer.
- The last paragraph is the promise: what this study did, in which model, with which intervention,
  and the main outcome. It is not a place to preview the Discussion.
- Do not review the literature. An Introduction that summarises the field builds no case for the
  question.

### Methods

Methods read as a story when they are a sequence of events, not a list of ingredients. Lead the
reader through the procedure in the order things happened to the animal or the sample: induction,
then treatment, then measurement, then analysis.

- Say why a measurement was chosen when the choice is not obvious, in one clause, once.
- Keep the replication details. They are the difference between a methods section and a summary.
- The order of subsections follows the reader's model of the experiment, which is usually not the
  order the assays were run in.

### Results

The Results section is the argument, and each paragraph is one step of it. This is where "reads like
a story" is most often misunderstood: it does not mean suspense. It means that each paragraph takes
up what the previous paragraph left open, and settles it.

- Order by logic, not by chronology. The reader does not need to know what was done first, only what
  had to be established first for the next thing to mean anything.
- The first paragraph has a special job: it tells the reader the approach, and gives the gist of any
  method the paper turns on, for readers who will never read the Methods.
- Each later paragraph opens with a sentence that sets up what it answers, and closes with the
  answer as a plain declarative sentence. Those closing sentences, read in sequence, should be the
  paper's argument.
- Vary the set-ups. A literal question is fine where it is the natural way in; the same frame
  opening every paragraph is a formula, and the reader hears it as one.
- Point to each figure once, where it does its work. A figure title states the conclusion; the
  legend explains how it was obtained.
- No interpretation, no comparison with other papers, and no result the argument does not use.
  Extras go to supplementary material or to another paper.

What may never be dropped is a result that calls the conclusion into question. That is the hard
rules, not a story rule: select what to present, but do not hide what contradicts. If a result
weakens the claim, present it and explain why the claim survives, or weaken the claim.

### Discussion

The Discussion widens the funnel back out, in the reverse order of the Introduction.

1. The principal finding, in one sentence, in words, without numbers. This is the sentence a reader
   should be able to repeat a year later.
2. What it means, held inside what was measured.
3. How it sits with prior work: agreement, disagreement, and a specific reason for any disagreement
   (model, dose, duration, assay, species).
4. The mechanism that would explain it, hedged to the evidence: say what was measured, what the
   mechanism would predict, and what was not tested.
5. What follows: the clinical or experimental implication, without promising practice change from
   one study.
6. Limitations, specific and owned, second to last.
7. The conclusion, and the next experiment by name.

That is the craft of the section. What a pharmacology Discussion is allowed to claim at each move —
the primary outcome in the opening, balanced comparison, the manipulation gate on a causal
mechanism, the statistical constraints, translational wording, limitations with a direction of bias
— is in `discussion-guide.md`.

**Here paragraphs lead with their point.** Unlike the Results, a Discussion paragraph opens with the
claim it is making and spends the rest of its length on support and context. The reader already has
the data; what they need is to know, from the first sentence, which way each paragraph is going.

Where the Discussion is long enough for subsections, each subsection makes one point: the
conclusion, the results that support it, and the literature. A subsection that recites results is a
second Results section.

### Limitations

Limitations are part of the story, not an apology bolted on at the end. A limitation named before a
reviewer names it costs nothing; the same limitation found by a reviewer costs a revision. Say what
each limitation means for the reader's confidence, and what it does not touch, not merely that it
exists.

## 5. What "reads like a story" does not mean

The phrase invites four mistakes. All four are common in submitted manuscripts.

**It does not mean suspense.** Do not withhold the finding to create tension. The answer goes in the
title, the abstract and the last paragraph of the Introduction. A reader who has to reach the
Discussion to learn what happened has been failed, not entertained.

**It does not mean selling.** Dahlstrom's review of narrative in science communication finds that
narratives give non-expert audiences better comprehension, interest and engagement, and are
intrinsically persuasive, a use that raises ethical considerations. In a manuscript the persuasion
has to be earned by the evidence in the same paragraph. Overstatement near the source travels:
Sumner and colleagues compared 462 university press releases with the peer-reviewed papers behind
them, and found that when a release exaggerated beyond its paper, the news stories that followed
were far more likely to carry the same exaggeration.

**It does not mean chronology.** The order of execution is not the order of the argument. A paper
that follows the bench diary makes the reader reconstruct the logic.

**It does not mean a hook at any cost.** A vivid opening sentence that is not the actual problem is a
promise the paper will not keep, and reviewers read it as a bid for attention. The hook in a
scientific paper is a specific, consequential problem, stated early.

## 6. Checks before you call a draft finished

1. **The topic-sentence test.** Read only the first sentence of every paragraph in a section, in
   order. If that sequence does not tell the section's argument, the paragraphs are not doing their
   job. `scripts/story_skeleton.py` prints this list for you.
2. **The answer test, for the Results.** Read only the last sentence of every Results paragraph, in
   order. Those sentences are the argument. If one of them restates its own paragraph, delete it and
   let the paragraph end on the finding. Do not run this test on the Discussion, whose paragraphs
   put the claim first.
3. **The paragraph-job test.** For each Results paragraph, write its question in the margin; for
   each Discussion paragraph, its claim. A paragraph with neither can be cut or merged.
4. **The year test.** Can a reader who finished the paper a year ago state the finding, with its
   model and its direction, in one sentence? If not, the punchline is not doing its work.

What `style_lint.py` reports about this, and how much weight each carries:

- **A paragraph that closes by restating its opening** is a flag. It adds length and dilutes the
  point. End on the finding and let the next paragraph pick it up.
- **A long paragraph with no short sentence** is an *advisory note only*. It is never counted as a
  flag and it is never a rule to satisfy. Sentence length follows the content: a short sentence is
  right where a point deserves to land, but a short sentence added to quiet the linter is a tic, and
  it is the easiest place for a claim larger than the data to slip in ("The effect was complete.").
  If every sentence in a paragraph is long because each one carries a qualifier the data need, leave
  the paragraph alone.

## 7. Before and after

Every example here is invented, including every value. Markers go at the end of the sentence they
govern, never inside it: the counting scripts treat the rest of a line after `AUTHOR-INPUT` as part
of the marker.

### Methods: chronology into a sequence the reader can follow

> Mice received 3% DSS in their drinking water for five days. Then they were weighed daily. Compound
> A was given from day 1. On day 8 the colons were removed. Then colon length and MPO activity were
> measured.

> Colitis was induced with 3% DSS in the drinking water for five days, and compound A was given
> orally from day 1. Body weight was recorded daily, and colon length and MPO activity were measured
> at necropsy on day 8. ⚠️ AUTHOR-INPUT: dose, vehicle and dosing schedule of compound A

Every detail of the first version survives in the second. Rewriting for order is never a reason to
lose one.

### Introduction: generic opening into a real problem

> Oxidative stress plays a crucial role in the pathogenesis of intestinal inflammation, and there has
> been increasing interest in natural anti-inflammatory compounds in recent years.

> Ulcerative colitis often relapses despite maintenance treatment. ⚠️ NEEDS-CITATION
>
> Compound A lowers colonic cytokine release in experimental colitis, but the studies that showed it
> did not measure neutrophil recruitment, so whether it acts there as well is open. ⚠️ NEEDS-CITATION

The gap is stated about specific studies, which the citation layer can find and the verifier can
check, not as a claim that nobody has ever looked.

### Results: buried emphasis into the stress position

> A reduction in colonic MPO activity, together with an increase in colon length, was observed in
> the compound A group compared with the DSS group on day 8.

> On day 8, mice given compound A had lower colonic MPO activity and longer colons than mice given
> DSS alone. ⚠️ AUTHOR-INPUT: both values with dispersion and n

Both findings stay. The fix moves them into the stress position; it does not choose between them.

### Results: a paragraph that sets up what it answers

> A fall in MPO activity could mean fewer neutrophils entering the colon or less activation of those
> already there. ⚠️ AUTHOR-INPUT: the measurement that separates the two, if one was made
>
> ⚠️ AUTHOR-INPUT: the result, and the one-sentence answer it supports; if nothing separated the
> two, the closing sentence says the question remains open

### Results: restating close into a close that adds something

> Colon length was greater in the compound A group than in the DSS group. Body weight loss did not
> differ between groups. In summary, compound A protected colon length but not body weight.

> Colon length was greater in the compound A group than in the DSS group, while body weight loss did
> not differ. ⚠️ AUTHOR-INPUT: both values with dispersion and n
>
> Body weight was the only systemic measure taken, so the study cannot say whether the protection
> extended beyond the colon.

The new last sentence is not a summary. It tells the reader what the pair of results can and cannot
carry, which is the answer to the question the paragraph asked.

### Discussion: comparison with prior work

> Our results are consistent with previous studies showing the anti-inflammatory effects of
> compound A. However, some studies have reported different results. ⚠️ NEEDS-CITATION

> Compound A reduced colonic neutrophil activity in DSS colitis, as it did in the one earlier study in
> the same model. ⚠️ NEEDS-CITATION
>
> It did not shorten disease duration, unlike in TNBS colitis. ⚠️ NEEDS-CITATION
>
> The two studies differ in model and in dosing, and either difference could explain the
> disagreement; this study cannot say which. ⚠️ AUTHOR-INPUT: confirm which dosing details differ,
> once the citation layer has supplied the earlier study

Each paragraph leads with its claim. "Consistent with previous studies" becomes a named agreement,
"different results" becomes a named disagreement, and the reason offered is hedged to what is
actually known. The earlier study's dose is a fact about the literature: it comes from the source
once the citation layer has found it, never from memory.

### Discussion: limitations as part of the story

> This study has some limitations. First, the sample size was small. Second, only male mice were
> used. Third, the mechanism was not fully elucidated. Further studies are needed.

> Only male mice were studied, so the result says nothing yet about females, in whom DSS injury is
> reported to differ. ⚠️ NEEDS-CITATION
>
> With the group sizes used, a small effect on body weight could have been missed, which makes the
> null weight result the weaker of the two findings. ⚠️ AUTHOR-INPUT: n per group, and the power
> calculation if one was done
>
> Neither limitation touches the colon result, which rests on two measures that moved together.

Each limitation now says what it means for the reader's confidence and what it leaves standing.
"The mechanism was not fully elucidated" moves to the mechanism paragraph, where it belongs, and
"further studies are needed" goes: the next experiment is named in the closing paragraph or not at
all. `discussion-guide.md` adds the direction of bias and the fix each limitation should carry, and
names the next-step experiments a pharmacology paper can offer.

### Discussion: mechanism hedged to the evidence

> Compound A exerts its protective effect by inhibiting NF-κB signalling, thereby reducing
> neutrophil infiltration and oxidative damage.

> The fall in MPO activity fits reduced neutrophil recruitment, which inhibition of NF-κB would
> produce. ⚠️ NEEDS-CITATION
>
> NF-κB activity was not measured here, so this is a mechanism the data are consistent with, not one
> they test. ⚠️ AUTHOR-INPUT: the experiment that would test it, if the author wants to name one

The first version states a pathway as fact, in one sentence, from data that never touched it. The
second says what was measured, what the mechanism would predict, and what was not tested, which is
the hedging ladder in `section-moves.md` applied to a mechanism. NF-κB was never manipulated here,
so the causal wording of the first version is unavailable at every rung, not merely too strong:
`discussion-guide.md` states that as a gate. The mechanism still gets its paragraph — the second
version is what discussing it looks like.

## 8. Sources

Each line says what this file takes from the source and how far that was checked. "Checked" means
the sentence in this file was compared with the source's own text when the file was written.

- **Mensh B, Kording K.** Ten simple rules for structuring papers. *PLOS Comput Biol*
  2017;13(9):e1005619. https://doi.org/10.1371/journal.pcbi.1005619
  Supports, checked against the full text: the Rule of One; context, content and conclusion at the
  paper and paragraph scales, applied differently by each section; the Results paragraph rule
  (quoted above, from the Results section of the paper); Discussion paragraphs that start from a
  strength or weakness; no zig-zag; parallelism; the abstract that narrows to the open question.
- **Gopen GD, Swan JA.** The Science of Scientific Writing. *American Scientist* 1990;78(6):550-558.
  https://www.usenix.org/sites/default/files/gopen_and_swan_science_of_scientific_writing.pdf
  Supports: topic and stress positions; old information before new; subject before verb; the action
  in the verb; one unit, one point. The link resolves to the paper; the summary here is not a quote.
- **Montagnes DJS, Montagnes EI, Yang Z.** Finding your scientific story by writing backwards.
  *Mar Life Sci Technol* 2022;4(1):1-9. https://doi.org/10.1007/s42995-021-00120-z
  Supports, checked against the full text: the punchline; no more than three take-home messages;
  the writing order Results, Methods, refined Discussion, Introduction, Abstract, Title.
- **Sanes JR.** Tell me a story. *eLife* 2019;8:e50527. https://doi.org/10.7554/eLife.50527
  Supports, checked against the full text: start with the answer and work out what the question
  should have been; the order of presentation need not be the order of execution; a paper is not an
  autobiography. Not from Sanes: the rule against dropping a contradicting result, which is this
  plugin's hard rule.
- **Schimel J.** *Writing Science*. Oxford University Press, 2012.
  https://schimelwritingscience.wordpress.com/
  Background reading on structure in scientific writing. Not quoted here.
- **Gernsbacher MA.** Writing empirical articles: transparency, reproducibility, clarity, and
  memorability. *Adv Methods Pract Psychol Sci* 2018;1(3):403-414.
  https://doi.org/10.1177/2515245918754485
  Supports, checked against the abstract only: writing narratively, the hourglass shape of
  empirical articles, and memorability as a goal of writing.
- **Dahlstrom MF.** Using narratives and storytelling to communicate science with nonexpert
  audiences. *PNAS* 2014;111(suppl 4):13614-13620. https://doi.org/10.1073/pnas.1320645111
  Supports, checked against the abstract: narratives give non-expert audiences better comprehension,
  interest and engagement, and are intrinsically persuasive, which raises ethical considerations.
- **Sumner P, et al.** The association between exaggeration in health related science news and
  academic press releases: retrospective observational study. *BMJ* 2014;349:g7015.
  https://doi.org/10.1136/bmj.g7015
  Supports, checked against the abstract: in 462 press releases from 20 UK universities,
  exaggeration in the news was strongly associated with exaggeration already present in the press
  release, measured against the peer-reviewed paper. It does not show exaggeration in the papers
  themselves, which were the comparison standard.
- **Sollaci LB, Pereira MG.** The introduction, methods, results, and discussion (IMRAD) structure:
  a fifty-year survey. *J Med Libr Assoc* 2004;92(3):364-367.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC442179/
  Background: where IMRaD came from, and how recently it standardised. Not quoted here.
- **British Journal of Pharmacology.** Author guidelines.
  https://bpspubs.onlinelibrary.wiley.com/hub/journal/14765381/author-guidelines.html
  Supports, checked against the page: four structured abstract headings, and Key Results "without
  quantitative details", with an example of an appropriate Key Result that still states an effect
  size.

Journal requirements change. Read the target journal's current instructions before the first draft,
not before submission.
