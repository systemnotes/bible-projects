# Revelation — German→English Translation Project

Translation of Johann Wilhelm Petersen's *Das Geheimniß des in der letzten Zeit gebährenden
Apocalyptischen Weibes* (c. 1710) from German to English, with Bible quotes aligned to the KJV.

## Start here
- **`_derived/process_and_conversation.md`** — full writeup: what was done, findings, how to reproduce
- **`_derived/next_steps.md`** — concrete options for refining the remaining OCR gaps
- **`_derived/ocr_gaps_report.md`** — worst OCR pages, with images to check manually

## Read the book
- `_derived/Revelation_en_book.md` — master Markdown
- `_derived/Revelation_en_book.pdf` — print-ready (title page, TOC, page numbers)
- `_derived/Revelation_en_book.docx` / `.odt` — editable book formats

## Pipeline (reusable for other German documents)
```
_tools/prepare_blocks.py      German OCR  -> segmented blocks + verse refs
_tools/align_report.py        verse refs  -> exact KJV verse text
_tools/clean_en.py            clean English base from a machine translation
_tools/align_kjv_quotes.py    English quotes -> exact KJV quotes
_tools/assemble_book.py       -> final Markdown book
_tools/ocr_gaps.py            -> page-level OCR-quality report + page images
_tools/get_kjv_verse.py       -> KJV verse lookup helper
```
Swap `--source` (and keep `--kjv`) to run the same pipeline on another text.

## Reuse checklist for another German document

- Place the German OCR at the project root (e.g. `NewDoc_de.txt`) and the KJV
  at `sources/raw/kjv.txt` (already present; tab-separated `Book Chapter:Verse<TAB>Text`).
- Run each `_tools/*.py` script with `--help` for flags. Stages above are numbered
  so they run in order; outputs go to `_derived/` (git-ignored regenerables where
  appropriate).
- The `fill_kjv_gaps.py` tool (new in this session) auto-detects `[…]` gaps that sit
  inside a KJV quotation and attempts to fill the missing middle with exact KJV wording.
- After assembling the Markdown master, regenerate DOCX/ODT/HTML/PDF and copy into
  `docs/`; commit + push republishes GitHub Pages automatically.

## Publish
- **`PUBLISHING.md`** — how to publish to GitHub, GitHub Pages (site from `docs/`), and archive.org
- **`docs/`** — ready-to-serve GitHub Pages site: `index.html` landing page + HTML book + PDF/DOCX/ODT downloads

## Sources
- `Revelation_de.txt` — German OCR (Internet Archive id `10413571bsb`)
- `German_Revelation_notes_10413571bsb_text.pdf` — original scan (215 pp.)
- `Revelation_en-google-001.txt` — prior Google Translate pass
- KJV text: `/home/scottm/projects/bible/researchos/sources/raw/kjv.txt`
