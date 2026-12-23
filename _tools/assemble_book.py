#!/usr/bin/env python3
"""assemble_book.py — build the final Markdown book from the KJV-aligned text.

- YAML frontmatter (title/author/translator/scripture/date)
- Promotes section headings (Preface., § N., F. N.) to Markdown headings
- Replaces bare '...' gaps with a compact '[…]' marker
- Notes section: unresolved verse refs + gap counts by section + pointer to
  _derived/ocr_gaps_report.md
- Scripture index from the KJV alignment report
"""
import argparse, json, re, datetime

FRONT_MATTER = """---
title: "The Mystery of the Apocalyptic Woman Giving Birth in the End Times"
subtitle: "With Which a New Church Era Begins, and Which Is the Great Sign in Heaven — Opened according to Its True Meaning, especially from Revelation 12"
author: "Johann Wilhelm Petersen (1649–1727)"
translator: "English translation from the German edition (Bavarian State Library scan, archive.org id 10413571bsb)"
scripture: "King James Version (KJV) — quoted passages aligned to KJV"
date: "{date}"
rights: "Public domain source; translation and notes free to use"
lang: en
---

"""


def promote_headings(lines):
    out = []
    for l in lines:
        s = l.rstrip()
        stripped = s.strip()
        if stripped in ('Preface.', 'Preface'):
            out += ['', '# Preface', '']
            continue
        if re.fullmatch(r'[.…]{2,}\s*Preface\.?', stripped):
            out += ['', '# Preface', '']
            continue
        m = re.match(r'^\s*[§F]\.?\s*(\d+)\.\s*', s)
        if m:
            out += ['', f'## § {m.group(1)}', '']
            rest = s[m.end():].strip()
            if rest:
                out.append(rest)
            continue
        out.append(l)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--source', required=True)
    ap.add_argument('--report', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    lines = open(args.source, encoding='utf-8').read().splitlines()
    body = promote_headings(lines)
    body_text = '\n'.join(body)

    # Count gaps per section
    section = 'Front matter'
    gaps = {}
    for l in body:
        m = re.match(r'^## § (\d+)', l)
        if m:
            section = f'§ {m.group(1)}'
        if l.strip() == '# Preface':
            section = 'Preface'
        n = len(re.findall(r'\.\.\.|…', l))
        if n:
            gaps[section] = gaps.get(section, 0) + n
    # Compact gap marker in the body
    body_text = re.sub(r'(?:(?:\.\.\.|…)\s*){1,}', '[…] ', body_text)

    # Unresolved verse refs from the German alignment report (if present)
    unresolved = []
    journal = '_derived/blocks_de.jsonl'
    try:
        for line in open(journal, encoding='utf-8'):
            b = json.loads(line)
            for r in b.get('refs', []):
                if not r['resolved']:
                    unresolved.append(f"§-block {b['id']}: `{r['raw'].strip()}`")
    except FileNotFoundError:
        pass

    # Scripture index
    idx = {}
    try:
        for line in open(args.report, encoding='utf-8'):
            r = json.loads(line)
            if r.get('kind') == 'aligned':
                idx[r['ref']] = idx.get(r['ref'], 0) + 1
    except FileNotFoundError:
        pass

    parts = [FRONT_MATTER.format(date=datetime.date.today().isoformat())]
    parts.append('# The Mystery of the Apocalyptic Woman\n')
    parts.append('*A translation of Johann Wilhelm Petersen, "Das Geheimniß des in der letzten Zeit gebährenden Apocalyptischen Weibes."*\n')
    parts.append('\n---\n')
    parts.append(body_text)
    parts.append('\n\n---\n\n# Notes\n')
    parts.append('Passages marked **[…]** were not recoverable from the scan\'s OCR (usually Greek or Latin words,')
    parts.append('marginal notes, or badly scanned lines). A page-level list of the worst OCR pages,')
    parts.append('with rendered images for manual checking, is in `_derived/ocr_gaps_report.md`.\n')
    parts.append('## Gaps by section\n')
    parts.append('| Section | gap markers |')
    parts.append('|---|---|')
    for sec in sorted(gaps, key=lambda x: -gaps[x]):
        parts.append(f'| {sec} | {gaps[sec]} |')
    parts.append(f'\n**Total gap markers: {sum(gaps.values())}**\n')
    if unresolved:
        parts.append('## Unresolved verse references\n')
        for u in unresolved:
            parts.append(f'- {u}')
        parts.append('')
    parts.append('# Scripture Index (KJV-aligned passages)\n')
    if idx:
        for ref in sorted(idx):
            parts.append(f'- {ref}')
    else:
        parts.append('_None aligned._')

    open(args.out, 'w', encoding='utf-8').write('\n'.join(parts) + '\n')
    print(f'wrote {args.out}: {sum(gaps.values())} gap markers, {len(unresolved)} unresolved refs, {len(idx)} index refs')


if __name__ == '__main__':
    main()
