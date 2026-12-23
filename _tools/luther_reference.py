#!/usr/bin/env python3
"""luther_reference.py — build a German (Luther 1545) vs English (KJV) table
for every verse reference detected in the German OCR.

German text is fetched from getbible.net (luther1545) and cached locally so we
can restore/verify quoted verses that the OCR garbled. English is from kjv.txt.

Usage:
  python3 -I luther_reference.py --blocks _derived/blocks_de.jsonl \
      --kjv /home/scottm/projects/bible/researchos/sources/raw/kjv.txt \
      --out _derived/verse_reference_table.md --cache _derived/luther_cache
"""
import argparse, json, os, re, subprocess, sys
import os

BOOK_NUM = {
 'Genesis':1,'Psalms':19,'Isaiah':23,'Jeremiah':24,'Daniel':27,'Hosea':28,
 'Joel':29,'Amos':30,'Micah':33,'Zechariah':38,'Malachi':39,'Matthew':40,
 'Mark':41,'Luke':42,'John':43,'Romans':45,'Corinthians':46,'Galatians':48,
 'Ephesians':49,'Hebrews':58,'James':59,'Peter':60,'Jude':65,'Revelation':66,
}

def fetch_chapter(booknum, chapter, cache):
    os.makedirs(cache, exist_ok=True)
    path = os.path.join(cache, f'{booknum}_{chapter}.json')
    if os.path.exists(path):
        try:
            return json.load(open(path, encoding='utf-8'))
        except Exception:
            pass
    url = f'https://api.getbible.net/v2/luther1545/{booknum}/{chapter}.json'
    r = subprocess.run(['curl', '-s', '-m', '20', url], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except Exception:
        return None
    open(path, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False))
    return d

def load_kjv(path):
    idx = {}
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if '\t' not in line: continue
        ref, txt = line.split('\t', 1)
        m = re.match(r'((?:\d\s+)?[A-Za-z]+)\s+(\d+):(\d+)', ref)
        if m:
            idx[(m.group(1).lower(), int(m.group(2)), int(m.group(3)))] = txt.strip()
    return idx

def kjv_key(book):
    b = book.lower()
    if b == 'corinthians': return '1 corinthians'
    if b == 'peter': return '1 peter'
    return b

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--blocks', nargs='+', required=True)
    ap.add_argument('--kjv', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--cache', required=True)
    ap.add_argument('--luther', default=None, help='local Luther file (Book Chap:Verse<TAB>Text)')
    args = ap.parse_args()

    kjv = load_kjv(args.kjv)
    luth_local = {}
    if args.luther:
        for line in open(args.luther, encoding='utf-8'):
            if '\t' not in line: continue
            ref, txt = line.rstrip('\n').split('\t', 1)
            m = re.match(r'((?:\d\s+)?[A-Za-z ]+?)\s+(\d+):(\d+)', ref)
            if m:
                luth_local[(m.group(1).strip().lower(), int(m.group(2)), int(m.group(3)))] = txt.strip()
    # gather unique (book, chapter, verses) from blocks
    rows = []
    seen = set()
    for bf in args.blocks:
        for line in open(bf, encoding='utf-8'):
            b = json.loads(line)
            for r in b.get('refs', []):
                if not r['resolved']: continue
                book, chap = r['book'], r['chapter_num']
                verses = r.get('verses') or [1]
                key = (book, chap, tuple(verses), r['raw'].strip())
                if key in seen: continue
                seen.add(key)
                rows.append((book, chap, verses, r['raw'].strip()))

    out = ['# Verse reference table — German (Luther 1545) / English (KJV)', '',
           'For each verse reference detected in the German OCR. Use this to restore German',
           'wording where the OCR garbled a quote, and to confirm the KJV alignment.', '']
    fetched_ok = 0
    for book, chap, verses, raw in rows:
        bn = BOOK_NUM.get(book)
        if not bn:
            out.append(f'## {book} {chap}  (ref: `{raw}`)\n\n_[book not mapped]_\n')
            continue
        luther = {}
        if luth_local:
            for (bk, c, vv), txt in luth_local.items():
                if bk == book.lower() and c == chap:
                    luther[vv] = txt
            fetched_ok += 1
        else:
            d = fetch_chapter(bn, chap, args.cache)
            if d and 'verses' in d:
                for v in d['verses']:
                    luther[int(v['verse'])] = v['text'].strip()
                fetched_ok += 1
        out.append(f'## {book} {chap}  (ref: `{raw}`)')
        out.append('')
        for v in verses:
            de = luther.get(v, '[not found]')
            en = kjv.get((kjv_key(book), chap, v), '[not found]')
            out.append(f'- **{book} {chap}:{v}**')
            out.append(f'  - DE (Luther 1545): {de}')
            out.append(f'  - EN (KJV): {en}')
        out.append('')
    open(args.out, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(f'wrote {args.out}: {len(rows)} unique refs; fetched {fetched_ok} chapters')

if __name__ == '__main__':
    main()
