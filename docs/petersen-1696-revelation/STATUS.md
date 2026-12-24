Status of Petersen 1696 Revelation Commentary OCR + Pipeline State

Source: diglib.hab.de — https://diglib.hab.de/drucke/c-300-2f-helmst/start.htm (484-page microfilm scan)
OCR: Complete — _derived/helmst_tesseract_full.txt (252KB, 484 pages) + _derived/ocr_helmst/page_N.txt (484 files)
German source: _derived/Revelation_de_helmst.txt (pages 16–484 only; pages 1–15 are HAB licensing)

Current Pipeline State:
- prepare_blocks.py: gave 0 blocks (header detection fails on noisy Fraktur OCR)
- Next: run prepare_blocks.py with --no-header-gate or adjust LINE_NOISE thresholds
- align_report.py: would need blocks output
- assemble_book.py: would need KJV-aligned report

Reproducibility:
- Full OCR can be re-run: python3 -I _tools/tesseract_ocr.py --pdf drucke_c-300-2f-helmst_00001-00482.pdf --outdir _derived/ocr_helmst --combined _derived/helmst_tesseract_full.txt --dpi 300 --lang deu+Fraktur+grc+lat --psm 6 --workers 4
- Blocks can be re-created once header detection is fixed

Key Issues:
- OCR quality: moderate (microfilm scan; Fraktur-heavy; Kodak film edges visible on some pages)
- Section headers not detectable in current OCR
- 15 initial pages are HAB licensing text, skip when preparing German source
- No pre-existing English translation found online
