#!/usr/bin/env python3
"""get_kjv_verse.py — lookup KJV verse text for a German Bible reference.

Usage:
  python3 -I _tools/get_kjv_verse.py --book Offb --chapter XII --verses 3,4
  python3 -I _tools/get_kjv_verse.py --book Cor --chapter II --verses 14
  python3 -I _tools/get_kjv_verse.py --book Joh --chapter XV --verses 15
"""
import argparse
import os
import re
import sys

KJV_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sources','raw','kjv.txt')

BOOK_ALIASES = {
    'offb': 'Revelation', 'offenbarung': 'Revelation', 'apoc': 'Revelation',
    'joh': 'John', 'johannes': 'John',
    'matt': 'Matthew', 'matthäus': 'Matthew', 'matthaus': 'Matthew',
    'luc': 'Luke', 'lukas': 'Luke',
    'mar': 'Mark', 'markus': 'Mark',
    'gen': 'Genesis', 'ges': 'Genesis',
    'micha': 'Micah', 'michæ': 'Micah',
    'esa': 'Isaiah', 'jesaja': 'Isaiah',
    'jer': 'Jeremiah', 'jeremia': 'Jeremiah',
    'dan': 'Daniel',
    'hosea': 'Hosea', 'joel': 'Joel', 'amos': 'Amos',
    'zachar': 'Zechariah', 'maleach': 'Malachi',
    'psalm': 'Psalms', 'pſalm': 'Psalms',
    'ephes': 'Ephesians', 'epheser': 'Ephesians',
    'röm': 'Romans', 'romer': 'Romans', 'römer': 'Romans',
    'cor': 'Corinthians', 'korinther': 'Corinthians',
    'galat': 'Galatians', 'galater': 'Galatians',
    'hebr': 'Hebrews', 'hebräer': 'Hebrews',
    'petr': 'Peter', 'petrus': 'Peter',
    'jacobi': 'James', 'jakobus': 'James',
    'jud': 'Jude', 'judas': 'Jude',
}

MAX_CHAP = {
    'Revelation': 22, 'John': 21, 'Matthew': 28, 'Luke': 24, 'Mark': 16,
    'Genesis': 50, 'Micah': 7, 'Isaiah': 66, 'Jeremiah': 52, 'Daniel': 12,
    'Hosea': 14, 'Joel': 3, 'Amos': 9, 'Zechariah': 14, 'Malachi': 4,
    'Psalms': 150, 'Ephesians': 6, 'Romans': 16, 'Corinthians': 16,
    'Galatians': 6, 'Hebrews': 13, 'Peter': 5, 'James': 5, 'Jude': 1,
}


def roman_to_int(r):
    r = r.upper().rstrip('.')
    vals = {'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}
    total=0; prev=0
    for ch in reversed(r):
        v=vals.get(ch,0)
        total += v if v>=prev else -v
        prev=v
    return total


def load_kjv_index(path):
    index = {}
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line: continue
            parts = line.split('\t', 1)
            if len(parts) < 2: continue
            ref = parts[0].strip()
            m = re.match(r'((?:\d\s+)?[A-Za-z]+)\s+(\d+):(\d+)', ref)
            if not m: continue
            book_key = m.group(1).lower()
            chapter = int(m.group(2)); verse = int(m.group(3))
            index.setdefault(book_key, {})[(chapter, verse)] = parts[1].strip()
    return index


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--book', required=True)
    ap.add_argument('--chapter', required=True)
    ap.add_argument('--verses', default='', help='comma-separated verse numbers, or empty for whole chapter / first verse')
    ap.add_argument('--kjv', default=KJV_PATH)
    args = ap.parse_args()

    key = args.book.lower().replace('.', '')
    book = BOOK_ALIASES.get(key)
    if not book:
        print(f"[error: unknown German book abbreviation '{args.book}']", file=sys.stderr)
        sys.exit(2)

    # parse chapter
    if any(c in args.chapter for c in 'IVXLC'):
        chap = roman_to_int(args.chapter)
    else:
        chap = int(args.chapter)

    maxc = MAX_CHAP.get(book, 150)
    if not (0 < chap <= maxc):
        print(f"[error: chapter {chap} out of range for {book} (max {maxc})]", file=sys.stderr)
        sys.exit(2)

    index = load_kjv_index(args.kjv)
    # resolve case/prefix: try exact, lowercase, and numbered variants
    def _keys_for(b):
        bl=b.lower()
        cands=[bl]
        if bl in ('corinthians',): cands=['1 corinthians','2 corinthians']
        if bl in ('peter',): cands=['1 peter','2 peter']
        return cands
    book_keys=[k for k in _keys_for(book) if k in index]
    if not book_keys:
        print(f"[error: book '{book}' not in KJV index]", file=sys.stderr)
        sys.exit(2)
    if len(book_keys)>1:
        print(f"[note: '{book}' is ambiguous; using {book_keys[0]}]", file=sys.stderr)
    index_book = book_keys[0]

    verses_list = []
    if args.verses.strip():
        verses_list = [int(v) for v in re.findall(r'\d+', args.verses)]
    else:
        # whole chapter -> fetch all verses in chapter
        verses_list = sorted([v for (c, v) in index[index_book] if c == chap])
        if not verses_list:
            verses_list = [None]  # fallback to verse 1

    results = []
    for v in verses_list:
        if v is None:
            # try verse 1
            found = index[index_book].get((chap, 1))
            results.append(found if found else f"[{book} {chap}:1 not found]")
        else:
            found = index[index_book].get((chap, v))
            results.append(found if found else f"[{book} {chap}:{v} not found]")

    # print header + text lines
    for v, txt in zip(verses_list, results):
        label = f"{book} {chap}:{v}" if v is not None else f"{book} {chap}"
        print(f"{label} | {txt}")

if __name__ == '__main__':
    main()
