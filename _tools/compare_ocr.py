#!/usr/bin/env python3
"""compare_ocr.py — compare two OCR outputs page by page.

Scores each page's OCR quality using a simple German-plausibility heuristic and
reports which engine is better per page.

Usage:
  python3 -I compare_ocr.py --a _derived/Revelation_de_tesseract.txt \
      --b Revelation_de.txt --out _derived/ocr_comparison.md
"""
import argparse, re

VOWELS = set('aeiouäöüyAEIOUÄÖÜY')
FUNC = {'der','die','das','und','zu','in','von','mit','dem','den','ein','eine','auf',
        'ist','nicht','sich','ſich','des','als','auch','so','ſo','daß','dass','werden',
        'wird','hat','habe','ſey','ſeyn','nach','aber','ſie','sie','er','es','Gott','GOtt'}

def score(text):
    toks = re.findall(r"[A-Za-zÄÖÜäöüßſ]+", text)
    if len(toks) < 20:
        return (0.0, len(toks))
    real = [t for t in toks if len(t) >= 3 and (set(t) & VOWELS)]
    ratio = len(real) / len(toks)
    fw = sum(1 for t in toks if t in FUNC) / len(toks)
    return (0.6*ratio + 0.4*min(1.0, fw*8), len(toks))

def by_page(path, marker_prefix=None):
    data = open(path, encoding='utf-8', errors='replace').read()
    pages = {}
    if marker_prefix:
        cur = None; buf = []
        for line in data.splitlines():
            m = re.match(r'--- page (\d+) ---', line)
            if m:
                if cur is not None: pages[cur] = '\n'.join(buf)
                cur = int(m.group(1)); buf = []
            else:
                buf.append(line)
        if cur is not None: pages[cur] = '\n'.join(buf)
    else:
        for i, p in enumerate(data.split('\f'), 1):
            pages[i] = p
    return pages

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--a', required=True, help='tesseract combined file (has --- page N --- markers)')
    ap.add_argument('--b', required=True, help='archive OCR file (form-feed pages)')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    A = by_page(args.a, marker_prefix=True)
    B = by_page(args.b)
    rows = []
    winA = winB = 0
    for p in sorted(set(A) & set(B)):
        sa, ta = score(A[p]); sb, tb = score(B[p])
        if ta < 30 and tb < 30: continue
        better = 'tesseract' if sa > sb + 0.02 else ('archive' if sb > sa + 0.02 else 'tie')
        if better == 'tesseract': winA += 1
        elif better == 'archive': winB += 1
        rows.append((p, sa, sb, better))
    lines = ['# OCR comparison: Tesseract (Fraktur+deu+grc+lat) vs archive OCR', '',
             f'- pages compared: {len(rows)}',
             f'- tesseract better: {winA}', f'- archive better: {winB}',
             f'- ties: {len(rows)-winA-winB}', '',
             '| page | tesseract score | archive score | winner |', '|---|---|---|---|']
    for p, sa, sb, b in rows:
        lines.append(f'| {p} | {sa:.2f} | {sb:.2f} | {b} |')
    open(args.out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print(f'compared {len(rows)} pages: tesseract better on {winA}, archive better on {winB}, ties {len(rows)-winA-winB}')
    print(f'wrote {args.out}')

if __name__ == '__main__':
    main()
