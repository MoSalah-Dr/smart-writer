# Papers Examples & My Papers Style

**Do not put your files in this folder.** It is inside the installed plugin, and every plugin
update installs a fresh copy that holds only this README. Anything you add here stops being read at
the next update, and the old copy is deleted 14 days later. Before 0.2.8 this README said the
opposite: if you put papers here, move them.

Put papers by other authors and samples of your own writing in these two folders instead (both are
created automatically on first session start), and the `writer` reads them to learn how your field
and you actually sound — `Papers Examples/` first, then `My Papers Style/` — then writes in that
voice, in its own words:

| Folder | Used for | Scope |
|---|---|---|
| `~/Documents/Smart Writer/Papers Examples/` | 3–5 published Q1 papers by other authors, from your field, whose prose you admire | **Every paper.** (Windows: `C:\Users\<you>\Documents\Smart Writer\Papers Examples\`) |
| `~/Documents/Smart Writer/My Papers Style/` | 2–3 samples of your own past writing (papers, thesis chapters, grants) | **Every paper.** (Windows: `C:\Users\<you>\Documents\Smart Writer\My Papers Style\`) |
| `<paper folder>/Papers Examples/` | Journal models for one paper targeting a different journal | **One paper** (overrides the global `Papers Examples/` folder) |
| `<paper folder>/My Papers Style/` | Personal writing samples for one paper | **One paper** (overrides the global `My Papers Style/` folder) |

Neither folder is part of the plugin. No update, reinstall or uninstall touches them. If your
Documents folder is redirected (to OneDrive, for example), the writer still looks in
`Documents` under your home folder, so use `Smart Writer/Papers Examples/` and
`Smart Writer/My Papers Style/` there. No other folder is read: an old `style-examples/` folder is
ignored, so move its files into these two.

The rest of this file is about what to put in those folders.

## What to put here

**Three to five well-written papers by other authors, from your own field (`Papers Examples/`).**
Q1 journals, and ones you would be pleased to have written. Pick for prose, not for citations: a
paper whose Methods you could follow without re-reading a sentence, whose Discussion argues rather
than lists.

**Samples of your own writing (`My Papers Style/`).** This is the more valuable half. A past paper,
a thesis chapter, a grant section — anything you wrote and were happy with. Two or three is enough.
Without these the writer can only sound like a generic good paper; with them it can sound like you.

If a sample is something you wrote with a co-author, say so in the file name or a line at the top,
so the writer does not attribute someone else's habits to you.

## Format

No filename prefixes are required — putting journal models in `Papers Examples/` and your own
writing in `My Papers Style/` tells the writer each file's role automatically. Markdown or plain
text is best. PDFs can be read but convert badly — the text comes out with broken line breaks,
running heads and figure captions mixed into the prose — so if a PDF is all you have, paste the
sections you care about into a `.md` file instead. If you keep both versions of a paper, the writer
reads the text one. It reads every sample in a folder, or the first three alphabetically if there
are more. You do not need the whole paper: the Introduction and Discussion carry most of the
voice, and the Methods carry the field's conventions.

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
redistribute. The personal folders in Documents sit outside any repository. A paper folder's
`Papers Examples/` or `My Papers Style/` may not: if your paper folder is inside a git repository,
add both folders to that repository's `.gitignore`. This plugin's own `.gitignore` already excludes
both folders at any depth, and this README is the only file in that path that the plugin ships.
