# Changelog

Notable changes to the English translation, German source text, and tooling.
Versioning is [semantic](https://semver.org/): MAJOR.MINOR.PATCH.

## [0.1.1] — 2026-12-23

### Translation
- Filled 7 of the 223 `[…]` OCR gaps (now 216 remaining), verified against the improved
  300 dpi Tesseract German (`Revelation_de_tesseract300_filled.txt`) and the KJV:
  Rev 5:5 seal wording, Rev 12:11→12:12 transition, the "God, nor were they deemed
  worthy" line, and others.

### Documentation
- Added `_derived/report_log.md` — an index of every derived file and report with its
  purpose, generating tool, consumers, and status.
- Updated `PUBLISHING_STEPS.md` (high-level publish flow) and `PROCESS.md`.
- Updated `PUBLISHING.md` with the current repo/Pages state.

### Tooling
- Added `_tools/fill_kjv_gaps.py` — experimental detector for `[…]` gaps that sit
  inside a KJV quotation.

## [0.1.0] — 2026-12-23

First public release.

### Translation
- English text assembled from the machine-translation base, cleaned of archive.org chrome and OCR noise.
- Bible quotations aligned to the **King James Version** (`sources/raw/kjv.txt`).
- Author's own **analytical contents** (*Summarischer Entwurf*) translated and added.
- Section headings given titles derived from the author's index.
- Gap markers (`[…]`) kept where the source OCR was unrecoverable; a page-level OCR-gap report is included.

### German source
- `Revelation_de_luther_filled.txt` — German OCR with passages filled from **Luther 1545**
  (`sources/raw/luther1545.txt`): Rev 11:19–12:12, Rev 1:4–6, Isa 29:9–12, Ps 96:1–8,
  Isa 60:1–3, Dan 12:5–7, Jer 50:4–5.

### Tooling
- Reusable pipeline (`_tools/`): segmentation, KJV/Luther lookup, quote alignment,
  book assembly, Tesseract OCR, OCR comparison.

### Known limitations
- Some source sections are out of order (scan/column artifact).
- Residual prose `[…]` gaps remain where OCR was illegible.
- Greek/Latin words in the original are generally lost to OCR.
