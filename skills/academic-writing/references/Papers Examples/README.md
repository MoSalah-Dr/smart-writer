# Papers Examples & My Papers Style

**Do not put your files in this folder.** It is inside the installed plugin, and every plugin
update installs a fresh copy that holds only this README. Anything you add here stops being read at
the next update.

Instead, put papers by other authors and samples of your own writing in these two folders outside
the plugin (both are created automatically on first session start). The `writer` reads
`Papers Examples/` first, then `My Papers Style/`:

| Folder | What goes here | Scope |
|---|---|---|
| `~/Documents/Smart Writer/Papers Examples/` | 3–5 published Q1 papers by other authors, from your field, whose prose you admire | Every paper (Windows: `C:\Users\<you>\Documents\Smart Writer\Papers Examples\`) |
| `~/Documents/Smart Writer/My Papers Style/` | 2–3 samples of your own past writing (papers, thesis chapters, grants) | Every paper (Windows: `C:\Users\<you>\Documents\Smart Writer\My Papers Style\`) |
| `<paper folder>/Papers Examples/` | Journal models for one manuscript targeting a different journal | One paper (overrides the global `Papers Examples/` folder) |
| `<paper folder>/My Papers Style/` | Personal writing samples for one manuscript | One paper (overrides the global `My Papers Style/` folder) |

Neither folder is part of the plugin. No update, reinstall, or uninstall touches them. If your
Documents folder is redirected (to OneDrive, for example), the writer still looks in `Documents`
under your home folder, so use `Smart Writer/Papers Examples/` and `Smart Writer/My Papers Style/`
there. No other folder is read: an old `style-examples/` folder is ignored, so move its files into
these two.

## Format tips

- **Markdown (`.md`) or plain text (`.txt`) works best.** PDFs often convert with broken line
  breaks, running headers, and figure captions mixed into prose — if you only have a PDF, copy the
  Introduction, Methods, and Discussion into a `.md` file. If you keep both versions of a paper,
  the writer reads the text one.
- **The writer reads every sample in a folder**, or the first three alphabetically if there are
  more.
- **No filename prefixes required.** Placing journal papers in `Papers Examples/` and your own
  writing in `My Papers Style/` tells the writer each file's role automatically.
- If a personal sample was co-authored, note that at the top of the file so the writer does not
  attribute a co-author's habits to you.

## What the writer does with them

**Reads for rhythm, structure, and voice. Never for wording.**

- Sentence length and variation
- Paragraph openings and closings
- Field-appropriate hedging strength
- Introduction funnel (background -> gap -> aim)
- Active vs. passive preferences, UK/US spelling, Oxford comma
- Precision of field terminology

## The hard rule

**No wording is ever carried across.** Not a sentence, not a clause, not a distinctive phrase. The
writer extracts patterns, never text, and the `academic-writing` skill forbids copying source
wording outright.

The only exception is your own writing: if you explicitly ask in your brief to reuse a sentence
from one of your own samples, that is yours to reuse; the writer will never lift it unasked.

## Keep these folders out of anything you publish

These are other people's papers and your unpublished work, and nothing in them is yours to
redistribute. If a paper folder is inside a git repository, add `Papers Examples/` and
`My Papers Style/` to that repository's `.gitignore`. This plugin's own `.gitignore` already
excludes both folders at any depth.
