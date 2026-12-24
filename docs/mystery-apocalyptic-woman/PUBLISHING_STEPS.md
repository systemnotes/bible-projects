# Publishing steps — summary

The high-level steps actually used to put this project online, from raw scan to
published book. Detailed per-file provenance is in `_derived/report_log.md`.

## Overview (high level)

```
raw scan (PDF)  →  OCR (archive + Tesseract)  →  segment & clean
→  translate German → English  →  align quotes to KJV
→  fill OCR gaps (German/Luther + KJV)  →  assemble master Markdown
→  pandoc/WeasyPrint formats  →  docs/  →  git push  →  GitHub Pages
```

## 1. Local repo

```bash
cd ~/projects/bible/revelation
git init -b main
# .gitignore: Python, .venv, OS junk, regenerable OCR page images
git add -A
git commit -m "Initial import"
```

## 2. Build the book (from the Markdown master)

All translations and edits land in `_derived/Revelation_en_book.md`, then:

```bash
pandoc _derived/Revelation_en_book.md -o _derived/Revelation_en_book.docx --toc --standalone -f markdown-tex_math_dollars
pandoc _derived/Revelation_en_book.md -o _derived/Revelation_en_book.odt  --toc --standalone -f markdown-tex_math_dollars
pandoc _derived/Revelation_en_book.md -o _derived/Revelation_en_book.html --standalone --toc -f markdown-tex_math_dollars
_tools/.venv/bin/python -c "import weasyprint; weasyprint.HTML('_derived/Revelation_en_book.html').write_pdf('_derived/Revelation_en_book.pdf')"
```

## 3. Build the website folder (`docs/`)

- `docs/index.html` — Bible-projects landing page
- `docs/mystery-apocalyptic-woman/index.html` — this project's page (links to the book + downloads)
- `docs/mystery-apocalyptic-woman/Revelation_en_book.{html,pdf,docx,odt}` — the book
- `docs/mystery-apocalyptic-woman/Revelation_de_*.{txt,html}` — corrected German texts
- `docs/mystery-apocalyptic-woman/German_Revelation_notes_10413571bsb_text.pdf` — scanned source
- `docs/.nojekyll` — serve files as-is (no Jekyll processing)

Copy the built formats into docs:

```bash
cp _derived/Revelation_en_book.{html,pdf,docx,odt} docs/mystery-apocalyptic-woman/
```

## 4. Push to GitHub

```bash
git add -A && git commit -m "<what changed>" && git push origin main
```

Repo: https://github.com/systemnotes/bible-projects

## 5. GitHub Pages (automatic)

Pages is enabled on **main / `/docs`**, so every push to `main` republishes the site:

> https://systemnotes.github.io/bible-projects/

No extra step is needed after a push.

## 6. Later updates (the loop)

1. Edit the German text or English master (gap fills, verse fixes).
2. Regenerate formats (step 2) and copy into `docs/` (step 3).
3. Update `CHANGELOG.md`, bump `version:` in the frontmatter, and tag:

```bash
git tag v0.1.1 && git push --tags
```

## 7. Optional: archive.org (once the text is final)

See `PUBLISHING.md` (repo root) for the full recipe: install `internetarchive`,
`ia configure` with S3 keys, then `ia upload` with metadata linking back to the
original item `10413571bsb`. Recommended **only after** the translation is final,
because archive.org items are awkward to revise.

## Current state

- **Master text:** `_derived/Revelation_en_book.md` (216 `[…]` gaps remaining, from 223 initial).
- **Reports index:** `_derived/report_log.md` — purpose/provenance of every derived file.
- **Site:** https://systemnotes.github.io/bible-projects/
- **Version:** 0.1.0 (tag `v0.1.0`)
