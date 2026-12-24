# Anleitung zu gründlicher Verständniß der Heiligen Offenbahrung Jesu Christi

**English:** *A Guide to a Thorough Understanding of the Holy Revelation of Jesus Christ* (1696), by **Johanna Eleonora Petersen**.

This is a new document being processed with the same pipeline as the main
*Revelation* commentary project (Johann Wilhelm Petersen, c. 1710). Source: a
1696 commentary on the Holy Revelation (the "holy revelation of Jesus Christ"),
held at the Herzog August Bibliothek (diglib.hab.de), catalog id `drucke/c-300-2f-helmst`.

## Current state

- Source scan: `drucke_c-300-2f-helmst_00001-00482.pdf` (484 pages, mostly image-only;
  first ~15 pages contain HAB licensing/terms text)
- OCR: running (see `_derived/helmst_tesseract_full.txt` — not yet complete)
- Master English book: not yet produced
- Gap markers: not yet counted

## Key files

| Path | Purpose |
|------|---------|
| `Revelation_de_new.txt` (or `_derived/helmst_tesseract_full.txt`) | German OCR text (to be produced) |
| `_derived/helmst_tesseract_full.txt` | Combined Tesseract OCR output with `--- page N ---` markers |
| `_derived/blocks_new.jsonl` | Segmented German blocks (to be produced by `prepare_blocks.py`) |
| `README.md` / `PROCESS.md` | This documentation |

## Reuse checklist

All pipeline scripts in `_tools/` accept `--source` (and `--kjv`) so the same
pipeline runs on any German-source document:

1. `python3 -I _tools/prepare_blocks.py --source <NEW_DE.txt> --out _derived/blocks_new.jsonl`
2. `python3 -I _tools/align_report.py --blocks _derived/blocks_new.jsonl --out _derived/align_report_new.md`
3. `python3 -I _tools/clean_en.py <google-base> _derived/Revelation_en_clean_new.md _derived/cleaned_removed_new.txt`
4. `python3 -I _tools/align_kjv_quotes.py --source _derived/Revelation_en_clean_new.md --out _derived/Revelation_en_kjv_new.md --lower 0.78 --report _derived/kjv_align_report_new.jsonl`
5. `python3 -I _tools/assemble_book.py --source _derived/Revelation_en_kjv_new.md --report _derived/kjv_align_report_new.jsonl --out _derived/Revelation_en_book_new.md`

Then convert to DOCX/ODT/HTML/PDF with pandoc + WeasyPrint and copy into this directory.

See the main project root `README.md` for the full step-by-step list.
