# Publishing Guide

Three places we can publish, with tradeoffs.

---

## 1. GitHub repository (recommended first step)

`gh` is installed and authenticated as **systemnotes** (scopes: repo, workflow). To create and push:

```bash
cd /home/scottm/projects/bible/revelation
gh repo create bible-projects --public --source=. --remote=origin --push
```

Or make it private with `--private` (GitHub Pages on private repos requires a paid plan).

**What's committed:** source text, tools, derived Markdown/DOCX/ODT/PDF, docs. Large regenerable OCR page images are git-ignored.

**Repo size note:** ~18 MB, dominated by the 9.5 MB source PDF. That's fine for GitHub (100 MB hard limit per file). If the repo grows, consider Git LFS for PDFs.

The repo was created and pushed — see commit history. Current HEAD is on `main`.

---

## 2. GitHub Pages (free, static site)

The `docs/` folder is already prepared: `index.html` landing page + `mystery-apocalyptic-woman/` (project) containing the book formats, German texts, scanned PDF, CHANGELOG, and `.nojekyll`.

The landing page and project page are served from GitHub Pages:

> https://systemnotes.github.io/bible-projects/

Enable Pages from the `docs/` folder on `main` (already done; automatic on push).

Result: `https://systemnotes.github.io/bible-projects/`

The landing page links to the readable HTML book and to download formats.

---

## 3. archive.org (text upload) — what it takes

You said you don't know how; here's the whole picture.

**Why publish there:** the original lives on archive.org (`10413571bsb`), so linking an English translation as a new item is a natural home; it also makes the text discoverable and citable.

**What you need:**
1. A free archive.org account.
2. S3-like API keys from your account page: https://archive.org/account/s3.php (shows `access` key + `secret` key).
3. The `internetarchive` Python tool:
   ```bash
   python3 -m pip install --user internetarchive
   ia configure      # paste access + secret keys when prompted
   ```

**Upload an item:**
```bash
mkdir -p /tmp/ia-item
cp _derived/Revelation_en_book.pdf _derived/Revelation_en_book.docx \
   _derived/Revelation_en_book.odt _derived/Revelation_en_book.md \
   _derived/Revelation_de_tesseract.txt /tmp/ia-item/ 2>/dev/null
cp _derived/process_and_conversation.md /tmp/ia-item/README.md

ia upload revelation-petersen-en \
  --metadata='title="The Mystery of the Apocalyptic Woman (English translation)"' \
  --metadata='creator="Johann Wilhelm Petersen; English translation"' \
  --metadata='language=eng' \
  --metadata='mediatype=texts' \
  --metadata='collection=opensource' \
  --metadata='description="English translation of Petersen (c.1710) commentary on Revelation 12, KJV-aligned verses."' \
  --metadata='source="https://archive.org/details/10413571bsb"' \
  /tmp/ia-item/*
```

**Cautions:**
- Uploads are **public and effectively permanent** once archived (deletion is possible but leaves traces). Only upload if you're happy with that.
- The **German original is public domain** (1710); your **English translation is a new work** you own — publishing is your call.
- If you'd rather not manage keys, the web uploader at https://archive.org/upload/ works too (drag-and-drop + metadata form).
- Always **link back** to the original item (`10413571bsb`) via the `source` field.

**Should we?** My recommendation: yes, but *after* the final text is ready. Publish the GitHub repo + Pages first (easy to update), and only upload to archive.org once you consider the translation final, because archive.org items are awkward to revise.

---

## Suggested order

1. `gh repo create … --push` (repo) — done.
2. Enable Pages on `docs/` (website with downloads) — done, live at `https://systemnotes.github.io/bible-projects/`.
3. When the translation is final: archive.org upload via `ia` (optional; after final text).
