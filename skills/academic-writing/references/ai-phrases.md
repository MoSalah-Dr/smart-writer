# Phrases to avoid

These are the words and shapes that make prose read as machine-written, and they are the first
thing an experienced editor notices. Almost all of them are also simply weak writing: they add
length without adding information, which is why they were worth avoiding long before anyone
suspected a language model.

Cut them wherever they appear, including in the author's own text — but see **Legitimate uses** at
the end, because a few of these words are correct and necessary in a paper.

## Inflation

| Instead of | Write |
|---|---|
| delve into, dive into, unpack, explore | examine, measure, test — or just say what was done |
| shed light on, illuminate | shows, suggests |
| underscore, highlight, emphasise (of a result) | shows, indicates |
| plays a crucial role in | is required for, contributes to, regulates |
| serves as, functions as, acts as a | is |
| stands as, stands out as | is |
| is a testament to | shows |
| navigate the complexities of | deal with, in — or name the actual difficulty |
| leverage, utilise | use |
| facilitate | allow, cause, help |
| a wide range of, a myriad of, a plethora of | many — or give the number |
| robust (of a finding) | consistent, reproducible, large — say which |
| cutting-edge, state-of-the-art, groundbreaking, revolutionary, game-changing | drop it entirely |
| novel, first to show | drop it; the reader decides, and reviewers resent the claim |
| pivotal, paramount, vital, crucial, essential | important — or say why it matters |
| unprecedented | the largest reported, the first in this model — be specific |
| intricate, multifaceted, complex interplay | complicated — or describe the actual relationship |
| holistic, comprehensive | drop it, or say what was covered |
| landscape, realm, ecosystem, tapestry, symphony, era | drop the metaphor; name the field |

## Filler

| Instead of | Write |
|---|---|
| It is important to note that, It should be noted that, It is worth noting that | the sentence itself |
| It is well known that, It is widely accepted that | the statement, with its citation |
| In today's rapidly evolving …, In the modern era | the actual year or condition, or nothing |
| In order to | To |
| Due to the fact that, Owing to the fact that | Because |
| A number of | Several — or the number |
| At this point in time | Now, or the time point |
| In the context of | in, for, during |
| With regard to, In terms of | for, in, about |
| The present study aims to investigate | We measured …, This study tested whether … |
| In conclusion, To summarise | just conclude; no announcement needed |
| Further research is needed | name the specific experiment, or cut the sentence |
| Interestingly, Notably, Remarkably, Surprisingly, Importantly | cut; if it is interesting, the fact shows it |
| Moreover, Furthermore, Additionally (as a habit) | one of them, once; or restructure the paragraph |
| That being said, Having said that | However — or nothing |

## Openers that promise a story and do not tell one

These are the shapes that imitate an opening. Each one delays the actual problem by a sentence or a
paragraph, and a reviewer reads it as a bid for attention. They are not in the tables above because
the lint does not read this section: two of them are correct when they carry a real gap statement.

| Opener | What to do instead |
|---|---|
| In recent years, X has attracted increasing attention | Name the specific finding or problem that made it matter, with its citation |
| With the development of …, the importance of X has grown | Say what changed and what it changed about the problem |
| Little is known about X | Legitimate as a gap statement, but only after the reader has been shown why X matters. Never as the first sentence of a paper |
| X plays a crucial role in Y | Say what X does in Y, with the evidence |
| Despite advances in X, Y remains a major challenge | Name the advance and the specific thing it cannot do |
| There is a growing body of evidence that | The evidence itself, with its citation |
| The aim of this study was to investigate X | Keep it if the journal expects the formula, but say what was measured: We measured X in Y after Z |

## Structural tells

Words are the easy half. These shapes give prose away even after every phrase above is gone.

- **The triad.** Three items, three adjectives, three clauses, over and over: *accurate, reliable
  and reproducible*. Real sentences vary in length and in the number of things they list.
- **"Not only … but also"**, and its cousin *It's not just X, it's Y*. Almost always two plain
  sentences, or one with *and*.
- **A bolded lead-in on every bullet** of every list, each with the same rhythm. Vary it, or write
  a paragraph.
- **A heading above every three sentences.** Headings mark real divisions, not pacing.
- **Hedge stacks**: *may potentially suggest*, *could possibly indicate*. One hedge per claim.
- **Restating the question before answering it** at the start of every paragraph.
- **A summary paragraph that adds nothing**, placed after a section that already said it.
- **Perfectly even paragraphs** — four sentences each, all the same length, for a whole section.
- **Em-dashes used as the only pause** in every other sentence, where a comma, a full stop or
  parentheses would each be better somewhere.
- **The concluding uplift**: a final sentence about promise, potential or paving the way, attached
  to a result that does not support it.

## Legitimate uses

Do not mangle correct scientific usage in pursuit of this list.

- **significant / significantly** is correct and required for a statistical result: *significantly
  lower (p = 0.003)*. It is only a fault when it means "quite a lot" with no test behind it. Where
  you mean size, write *substantially*, or give the number.
- **novel** belongs in a cover letter, and in a methods sentence about a genuinely new compound or
  construct. It does not belong in the abstract's first line.
- **crucial, essential, required** are precise in biology: a gene can be *required* for a process.
  Keep them where they describe a necessity that was tested; cut them where they are enthusiasm.
- **robust** is a real statistical term (a robust estimator, robust to an assumption). Keep that.
- **complex** is correct for a protein complex, and for a genuinely non-linear relationship.
- **Moreover, Furthermore, However, Therefore** are proper connectives. The fault is using one at
  the head of every paragraph, not using them at all.
- **Established phrasing** some journals require — *The aim of this study was to …*, *Data are
  presented as mean ± SD* — stays. Follow the journal over this file.

## When revising someone else's draft

Cutting one of these phrases usually shortens a sentence without changing what it claims, so it is
safe. But check each one: *plays a crucial role in* sometimes stands in for a claim the author
cannot yet make, and replacing it with *is required for* makes a stronger assertion than the
evidence supports. If removing the padding would sharpen a claim beyond the data, leave the
sentence and raise it in your report instead.

## Plain words, not decorated ones

The writer's hard rule 9. A dressed-up word tells the reader nothing the plain one does not.

`style_lint.py` does not read this section: judging one of these swaps needs the sentence. Three of
the words below are also rows in the **Filler** table above, so those three *are* flagged
mechanically — `facilitate`, `utilise` and `due to the fact that`. Where a word appears in both
places, this section's replacement is the one to use.

- *augment* → increase
- *elevate* → raise, increase
- *diminish* → reduce, lower
- *curtail* → reduce
- *escalate* → increase, worsen
- *facilitate* → help, allow — **never "cause"**, which asserts a mechanism the sentence had not
  claimed (the Filler row above offers "cause"; do not take it)
- *elucidate* → explain, show — "show" only where the data show it, "explain" only where the paper
  explains it; otherwise write what was measured
- *utilise* → use
- *exhibit* → show, have
- *demonstrate*, meaning show → show
- *possess* → have
- *prior to* → before
- *subsequent to* → after
- *in the event that* → if
- *due to the fact that* → because
- *a majority of* → most

**No swap may claim more than the word it replaces.** A plainer word that adds a cause, a mechanism
or a strength the sentence had not earned is the wrong swap, however plain; if every plainer word
would claim more, the original stays and the writer raises it. Where one effect recurs, the writer's
rule 7 picks the plain word and keeps it: this list is not a menu to vary.

Field terms such as *attenuate*, *inhibit*, *express* and *upregulate* are names for things, not
decoration, and are left alone; so are *elevated* as a clinical finding (elevated ALT, elevated blood
pressure) and *facilitated* in a mechanistic term (facilitated diffusion). None of this reaches a
sentence carrying `⚠️ NO-SOURCE` or `⚠️ DISPUTED`, which the writer's rule 4 puts out of reach, or
the author's own claim, which rule 6 protects.
