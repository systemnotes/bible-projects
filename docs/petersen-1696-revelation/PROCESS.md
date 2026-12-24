# Process — Petersen 1696 Revelation Commentary (in progress)

A short, reproducible overview of how this English translation is being built,
using the same reusable pipeline as the main *Revelation* commentary project.

## Source

- **Author:** Johanna Eleonora Petersen
- **Title:** *Anleitung zu gründlicher Verständniß der Heiligen Offenbahrung Jesu Christi*
  (A Guide to a Thorough Understanding of the Holy Revelation of Jesus Christ)
- **Date:** 1696 (Magdeburg, Müller)
- **Digitized at:** Herzog August Bibliothek Wolfenbüttel —
  https://diglib.hab.de/drucke/c-300-2f-helmst/start.htm
- **Catalog ID:** `drucke/c-300-2f-helmst` (PPN: 583316042)
- **Local scan:** `drucke_c-300-2f-helmst_00001-00482.pdf` (484 pages; first ~15 pages are HAB
  licensing terms; pages ~16–484 are the book content)
- **Bible texts (local copies in `sources/raw/`):** `kjv.txt` and `luther1545.txt`

## Pipeline (reusable, in `_tools/`)

Same scripts as the main project, run with `--source` pointed at this document's
German OCR text:

| Step | Tool | What it does |
|------|------|--------------|
| 1 | `prepare_blocks.py` | Segment OCR into ordered blocks; detect & resolve verse references |
| 2 | `align_report.py` | German verse refs → exact KJV verse text |
| 3 | `clean_en.py` | Clean a machine-translation English base |
| 4 | `align_kjv_quotes.py` | English quotes → exact KJV quotes |
| 5 | `assemble_book.py` | Assemble final Markdown book |

## OCR source notes

- Rendered from `drucke_c-300-2f-helmst_00001-00482.pdf` at 300 dpi, grayscale,
  Tesseract `script/Fraktur+deu+grc+lat`, PSM 6, output in `_derived/ocr_helmst/`
  and combined into `_derived/helmst_tesseract_full.txt` with `--- page N ---`
  markers.
- Skip pages 1–15 (HAB licensing text) when preparing the German source text.

## Status

- OCR: running (full 484-page OCR launched; `_derived/helmst_tesseract_full.txt`
  not yet complete)
- Master English book: not yet produced
- Gap count: pending

## Publish

Same as the main project: copy generated DOCX/ODT/HTML/PDF into
`docs/petersen-1696-revelation/`, commit, push — GitHub Pages rebuilds automatically.

## Known limitations

- OCR quality on the 17th-century Fraktur is noisy; gap markers (`[…]`) will be needed
  where text is unrecoverable.
- Greek words in the original were generally lost to OCR.
- Some page renders may be blank pages or illustration pages.
