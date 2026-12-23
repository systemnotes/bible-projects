# Next Steps: Refining the "text missing" gaps

## What the gaps actually are

Investigation of the original scan (`German_Revelation_notes_10413571bsb_text.pdf`) shows:

1. **The scan itself is very legible.** Pages render clearly in Fraktur (see `_derived/gaps_pages/*.png`). The problem is the Internet Archive OCR, not the source.
2. **Greek words are dropped entirely.** Example: in the Preface, Rev 17:5's Greek **μυστήριον** (mystery) is printed inline in the German sentence, but the PDF text layer contains **zero Greek characters** (`grep` of the whole text layer found none). Every Greek word became a gap.
3. **Latin phrases are partly preserved** but often mangled (e.g. `Caput & vinculum universorum`, `opera operato`).
4. **Column-order OCR errors** on some pages produce scrambled word salad (e.g. PDF page 16, 31, 50, 104, 123, 150).
5. **Marginal notes** (smaller type, possibly added later) were generally not captured.

## Where to look (page-level report)

`_derived/ocr_gaps_report.md` lists the worst OCR pages (score < 0.78, ≥ 60 tokens), sorted worst-first,
with printed page number, and rendered images in `_derived/gaps_pages/`.

Worst offenders identified:

| PDF page | printed page | OCR score | likely issue |
|---|---|---|---|
| 150 | 130 | 0.18 | column scramble |
| 31 | — | 0.18 | column scramble |
| 50 | — | 0.18 | column scramble |
| 123 | — | 0.24 | column scramble |
| 104 | — | 0.26 | column scramble |
| 16 | — | 0.28 | interleaved columns |
| 43 | — | 0.32 | heavy noise |
| 107 | — | 0.32 | heavy noise |

## Option A — Better OCR engine (recommended if you can install)

Tesseract is **not installed** here and `sudo` needs a password, so I could not install it.
If you run these (on this machine, in a terminal with `!` prefix or separately):

```bash
sudo apt update
sudo apt install -y tesseract-ocr tesseract-ocr-deu tesseract-ocr-script-fraktur tesseract-ocr-grc tesseract-ocr-lat
```

Then re-OCR every page image:

```bash
# render pages at 300 dpi
pdftoppm -r 300 -png German_Revelation_notes_10413571bsb_text.pdf /tmp/pg/p
# OCR each with Fraktur + German + Greek + Latin
for f in /tmp/pg/p-*.png; do
  tesseract "$f" "${f%.png}" -l deu+script/Fraktur+grc+lat --psm 6
done
```

This should recover most Greek/Latin and fix column order (`--psm` tuning helps).
Tesseract `script/Fraktur` is trained for black-letter type and is notably better than the archive's OCR.

## Option B — Vision-model transcription (no install)

A multimodal model can transcribe page images directly, including Greek/Latin and marginalia,
and can preserve the older spelling. Render pages (`_derived/gaps_pages/` already has 40) and
transcribe in batches. Best accuracy for the hardest pages; slower and may cost tokens.

## Option C — Manual transcription (no tools needed)

Use `_derived/gaps_pages/` images. Each is a clean 120-dpi render of one page. For each gap:
1. Open the page image.
2. Read the missing words (usually Greek/Latin or a scrambled line).
3. Paste into the corresponding `[…]` marker location in `_derived/Revelation_en_book.md`.

## Also: manual review of KJV suggestions

`_derived/kjv_align_report.jsonl` lists 52 "suggested" verse matches (ratio 0.62–0.78) that were
**not** auto-applied. Review each; if correct, rerun `align_kjv_quotes.py` with `--lower 0.66` to
apply them, or edit the Markdown directly.

## Rebuild after edits

```bash
python3 -I _tools/assemble_book.py --source _derived/Revelation_en_kjv.md \
  --report _derived/kjv_align_report.jsonl --out _derived/Revelation_en_book.md
pandoc _derived/Revelation_en_book.md -o _derived/Revelation_en_book.docx --toc
pandoc _derived/Revelation_en_book.md -o _derived/Revelation_en_book.odt --toc
pandoc _derived/Revelation_en_book.md -o _derived/Revelation_en_book.html --standalone --toc
_tools/.venv/bin/python -c "import weasyprint; weasyprint.HTML('_derived/Revelation_en_book.html').write_pdf('_derived/Revelation_en_book.pdf')"
```