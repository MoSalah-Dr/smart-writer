# Papers examples

**Do not put your files in this folder.** It is inside the installed plugin, and every plugin
update installs a fresh copy that holds only this README. Anything you add here stops being read at
the next update.

Put model papers and samples of your own writing in one of these instead, and the `writer` reads
them to learn how your field and you actually sound — then writes in that voice, in its own words:

| Folder | Used for |
|---|---|
| `~/Documents/Smart Writer/papers examples/` | **Every paper.** Your personal folder (auto-created on session start). On Windows that is `C:\Users\<you>\Documents\Smart Writer\papers examples\` |
| `<paper folder>/papers examples/` | **One paper**, typically when its target journal differs. If it holds any sample, the writer uses it and skips your personal folder for that paper |

Neither folder is part of the plugin. No update, reinstall or uninstall touches them. If your
Documents folder is redirected (to OneDrive, for example), the writer still looks in
`Documents` under your home folder, so use `Smart Writer/papers examples/` there. (For backwards
compatibility, legacy `style-examples/` folders are still checked as a fallback.)

The rest of this file is about what to put in those folders.

## What to put here

**Three to five well-written papers from your own field.** Q1 journals, and ones you would be
pleased to have written. Pick for prose, not for citations: a paper whose Methods you could follow
without re-reading a sentence, whose Discussion argues rather than lists.

**Samples of your own writing.** This is the more valuable half. A past paper, a thesis chapter, a
grant section — anything you wrote and were happy with. Two or three is enough. Without these the
writer can only sound like a generic good paper; with them it can sound like you.

If a sample is something you wrote with a co-author, say so in the file name or a line at the top,
so the writer does not attribute someone else's habits to you.

## Naming

Make the role obvious at a glance:

```
mine-2024-glp1-review.md
mine-thesis-chapter3.md
model-nature-metab-2023-beta-cell.md
model-diabetologia-2022-stz.md
```

`mine-` and `model-` are the only convention that matters. Markdown or plain text is best. PDFs can
be read but convert badly — the text comes out with broken line breaks, running heads and figure
captions mixed into the prose — so if a PDF is all you have, paste the sections you care about into
a `.md` file instead. You do not need the whole paper: the Introduction and Discussion carry most of
the voice, and the Methods carry the field's conventions.

## What the writer does with them

**Reads for rhythm, structure and voice. Never for wording.**

- How long are the sentences, and how much do they vary?
- How does a paragraph open, and does it close on a summary or move straight on?
- How is a claim hedged? What does this field's "may" sound like?
- Where does the Introduction turn from background to gap, and how many sentences does it spend?
- Does the author write "we measured" or "was measured"? UK or US spelling? Oxford comma?
- Which terms are used precisely, and which are left out as assumed knowledge?

## The hard rule

**No wording is ever carried across.** Not a sentence, not a clause, not a distinctive phrase. The
writer extracts patterns, never text, and the `academic-writing` skill forbids copying source
wording outright. A sentence from a model paper appearing in your manuscript is plagiarism, whoever
or whatever typed it — and the one in this folder is the easiest kind to catch, because the source
is sitting right there.

The exception is your own writing: a sentence you wrote yourself and want to reuse is yours to
reuse, but say so explicitly in the brief. The writer will not lift it on its own initiative.

## Keep these folders out of anything you publish

These are other people's papers and your unpublished work, and nothing in them is yours to
redistribute. The personal folder in Documents sits outside any repository. A paper folder's
`papers examples/` may not: if your paper folder is inside a git repository, add
`papers examples/` to that repository's `.gitignore`. This plugin's own `.gitignore` already excludes
any `papers examples/` folder at any depth, and this README is the only file in that path that the
plugin ships.
