# Process — How this translation was produced

A short, reproducible overview of how the English translation, its notes, and the
corrected German text were built and published.

## Source

- **Original:** Johann Wilhelm Petersen, *Das Geheimniß des in der letzten Zeit gebährenden
  Apocalyptischen Weibes* (c. 1710), Bavarian State Library scan, archive.org id `10413571bsb`
  (215 pages). Local copy: `German_Revelation_notes_10413571bsb_text.pdf`.
- **German OCR:** the archive's own OCR (`Revelation_de.txt`) plus a better re-OCR with
  Tesseract 5 (`Fraktur`, 300 dpi, PSM 3) — see `_derived/Revelation_de_tesseract300.txt`.
- **Bible texts (local copies in `sources/raw/`):**
  - `kjv.txt` — King James Version (tab-separated `Book Chap:Verse<TAB>Text`)
  - `luther1545.txt` — Luther 1545 (same format, English book names)

## Pipeline (reusable, in `_tools/`)

| Step | Tool | What it does |
|------|------|--------------|
| 1 | `prepare_blocks.py` | Segment OCR into ordered blocks; detect & resolve verse references |
| 2 | `clean_en.py` | Clean the machine-translation base (strip archive chrome + OCR noise) |
| 3 | `align_kjv_quotes.py` | Fuzzy-match English Bible quotes → exact KJV text + citation |
| 4 | `get_kjv_verse.py` | Look up a verse by German book abbrev / chapter / verses |
| 5 | `luther_reference.py` | Build German (Luther) vs English (KJV) reference table |
| 6 | `assemble_book.py` | Assemble final Markdown: frontmatter, titles, notes, index |
| 7 | `tesseract_ocr.py` | Re-OCR the scan with Tesseract |
| 8 | `compare_ocr.py` | Compare two OCR outputs page by page |
| 9 | `ocr_gaps.py` | Report the worst OCR pages + render page images for review |

## Key results

- **OCR:** 300 dpi Tesseract was better than the archive OCR on **86 of 207 pages**
  (worse on 11), especially on the badly scanned pages.
- **KJV alignment:** quoted Scripture replaced with exact KJV text (Rev 11:19–12:12,
  Rev 12:10–12, Rev 1:4–6, Rev 5:5, Rev 5:8–12, Rev 17:7, Isa 29:9–10, Isa 60:1–3,
  Dan 12:4, Dan 12:7, Deut 30:1–2, Deut 4:29, Jer 50:4–5, Ps 96:1–2, Matt 26:64, John 17:1, …).
- **German fills:** 14 garbled German passages restored from **Luther 1545**
  (`_derived/Revelation_de_tesseract300_filled.txt`).
- **Structure:** translated the author's own *Summarischer Entwurf* as an *Analytical
  Contents* section, and gave the § headings real titles from the index.
- **Notes:** passages the OCR could not recover are marked `[…]`; a page-level gap report
  is in `_derived/missing_text_areas.md` (with PDF page and the scan's printed page number).

## Publication

- **Repository:** GitHub `systemnotes/bible-projects` (source, tools, outputs).
- **Website:** GitHub Pages, served from `docs/` —
  https://systemnotes.github.io/bible-projects/
- **Formats:** Markdown master, HTML, DOCX, ODT, PDF, plus the scanned PDF and the
  German texts.
- **Versioning:** `CHANGELOG.md`, frontmatter `version`, and git tags (e.g. `v0.1.0`).

## OCR tips

- The scan has a **catchword** at the foot of most pages (the first word repeated from the top of the
  next page). This helps reconnect a page's last line with the next page's first word.
- Quarter-inch dark spots can hurt OCR; contrast/threshold tweaks were tried, but 300 dpi was the
  main improvement.

## Known limitations

- Some source sections are out of order (a scan/column artifact).
- Residual prose `[…]` gaps remain where the OCR was illegible.
- Greek and Latin words in the original were generally lost to OCR.

## Reports index

Purpose, provenance, and status of every derived file and report are documented in
`_derived/report_log.md` (in the repository). The report includes:

- **Pipeline and alignment reports:** `align_report.md`, `kjv_align_report.jsonl`,
  `verse_reference_table.md`, `blocks_de.jsonl`
- **OCR quality and comparison:** `ocr_comparison.md`, `ocr_comparison300.md`,
  `ocr_gaps_report.md`, `missing_text_areas.md`, `gaps_pages/`
- **English book formats:** `Revelation_en_book.{md,html,docx,odt,pdf}`
- **German texts:** `Revelation_de_luther_filled.txt`, `Revelation_de_tesseract300_filled.txt`
- **Gap-fill progress log:** chronological record of `[…]` markers resolved (223 → 216 so far)

## Reproduce

Commands for the individual stages are in `README.md`, `PUBLISHING.md`, and the docstrings
at the top of each script in `_tools/`.
