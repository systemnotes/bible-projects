# Publishing steps — summary

The steps actually used to put this project online.

## 1. Local repo

```bash
cd ~/projects/bible/revelation
git init -b main
# .gitignore: Python, .venv, OS junk, regenerable OCR page images
git add -A
git commit -m "Initial import"
```

## 2. Build the website folder (`docs/`)

- `docs/index.html` — landing page (links to the book + downloads)
- `docs/Revelation_en_book.html` — the book as HTML (pandoc)
- `docs/Revelation_en_book.{pdf,docx,odt}` — downloads
- `docs/Revelation_de_*.{txt,html}` — corrected German texts
- `docs/German_Revelation_notes_10413571bsb_text.pdf` — scanned source
- `docs/.nojekyll` — serve files as-is (no Jekyll processing)

Translations, edits, and format conversions all come from the Markdown master:

```bash
pandoc _derived/Revelation_en_book.md -o _derived/Revelation_en_book.docx --toc --standalone
pandoc _derived/Revelation_en_book.md -o _derived/Revelation_en_book.odt  --toc --standalone
pandoc _derived/Revelation_en_book.md -o _derived/Revelation_en_book.html --standalone --toc
_tools/.venv/bin/python -c "import weasyprint; weasyprint.HTML('_derived/Revelation_en_book.html').write_pdf('_derived/Revelation_en_book.pdf')"
cp _derived/Revelation_en_book.{html,pdf,docx,odt} docs/
```

## 3. Push to GitHub

```bash
gh repo create revelation-translation --public --source=. --remote=origin --push
```
(or create the repo in the web UI and `git remote add origin … && git push -u origin main`)

## 4. Turn on GitHub Pages

Settings → **Pages** → *Deploy from a branch* → branch **main**, folder **/docs** → Save.

Equivalent API call:

```bash
printf '{"source":{"branch":"main","path":"/docs"}}' \
  | gh api -X POST repos/<user>/revelation-translation/pages --input -
```

The site goes live at `https://<user>.github.io/revelation-translation/`.
Every subsequent push to `main` rebuilds it automatically.

## 5. Later updates

The loop is: edit the Markdown / German text → regenerate formats → copy into `docs/` →
commit → push. Update `CHANGELOG.md`, the `version:` in the frontmatter, and tag releases:

```bash
git tag v0.1.1 && git push --tags
```
