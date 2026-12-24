#!/usr/bin/env python3
"""prepare_blocks.py — Stage 1 of the German→English bulk pipeline.

Reads a messy OCR'd German source file and emits an ordered JSONL of cleaned
logical blocks (paragraphs / section headers), each with:
  id        : sequential id
  section   : current section name (e.g. 'Vorrede')
  type      : 'header' | 'text' | 'noise'
  text_de   : cleaned German text
  refs      : list of detected verse references {raw, book, chapter, verse, resolved}
  notes     : list of cleanup notes

Usage:
  python3 -I prepare_blocks.py --source Revelation_de.txt --out _derived/blocks_de.jsonl
"""
import argparse
import json
import re
import sys

ROMAN = re.compile(r'^(?=[MDCLXVI])M*(C[MD]|D?C{0,3})(X[CL]|L?X{0,3})(I[XV]|V?I{0,3})\.?\s*$')

BOOK_MAP = {
    'offb': 'Revelation', 'offenbarung': 'Revelation', 'apoc': 'Revelation', 'apocalyp': 'Revelation',
    'joh': 'John', 'johannes': 'John',
    'matt': 'Matthew', 'matthäus': 'Matthew', 'matthaus': 'Matthew',
    'luc': 'Luke', 'lukas': 'Luke',
    'mar': 'Mark', 'markus': 'Mark',
    'gen': 'Genesis', 'ges': 'Genesis',
    'micha': 'Micah', 'michæ': 'Micah',
    'esa': 'Isaiah', 'jesaja': 'Isaiah',
    'jer': 'Jeremiah', 'jeremia': 'Jeremiah',
    'daniel': 'Daniel',
    'hosea': 'Hosea', 'joel': 'Joel', 'amos': 'Amos',
    'zachar': 'Zechariah', 'sacharja': 'Zechariah', 'maleach': 'Malachi',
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

REF_RE = re.compile(
    r'(?P<book>[A-Za-zÄÖÜäöüßſ]+(?:\.\s*)?)'
    r'(?:c\.?\s*)?'
    r'(?P<chapter>[IVXLC]+|[0-9]+)'
    r'(?:b\.?\s*)?'
    r'(?:v\.?\s*(?P<verses>[0-9][0-9.\s]*))?',
)

LINE_NOISE = re.compile(r'^([0-9]+\s*|\.\s*|[^A-Za-zÄÖÜäöüßſ]{1,2}\s*)$')
ARCHIVE_JUNK = re.compile(
    r'(Skip to main content|Wayback Machine|Full text of|See other formats|'
    r'German - Detected|Bayer\. Staatsbibliothek|Sign up|Log in|More|'
    r'\d{9,}|5,?000|Google|Texts Video Audio Software Images Donate)'
)
NONLETTER_SHORT = re.compile(r'^[^A-Za-zÄÖÜäöüß]{1,4}$')
EXACT_JUNK = {'Texts', 'Video', 'Audio', 'Software', 'Images', 'Donate', 'More',
              'rennen', 'Dat', 'e', 'AJVn der letzten Zeit', '„ melde e',
              'ER angeets- 722 eee de,', 'Kit Wil = Ihe', 'ein',
              'f de ene, und geh Bonfiiseihad', 'ANN® M CG'}


def clean_text(line: str):
    s = line
    s = s.replace('ſ', 's').replace('ẞ', 'S')
    s = s.replace('⸗', '')
    s = re.sub(r'[ \t]+', ' ', s)
    return s.strip()


def roman_to_int(r: str):
    r = r.upper().rstrip('.')
    vals = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    total = 0
    prev = 0
    for ch in reversed(r):
        v = vals.get(ch, 0)
        total += v if v >= prev else -v
        prev = v
    return total


BOOK_MAX_CHAP = {
    'Revelation': 22,
    'John': 21,
    'Matthew': 28,
    'Luke': 24,
    'Mark': 16,
    'Genesis': 50,
    'Micah': 7,
    'Isaiah': 66,
    'Jeremiah': 52,
    'Daniel': 12,
    'Hosea': 14,
    'Joel': 3,
    'Amos': 9,
    'Zechariah': 14,
    'Malachi': 4,
    'Psalms': 150,
    'Ephesians': 6,
    'Romans': 16,
    'Corinthians': 16,
    'Galatians': 6,
    'Hebrews': 13,
    'Peter': 5,
    'James': 5,
    'Jude': 1,
}


def detect_refs(text):
    """Detect Bible verse references. Only match known German book abbreviations
    followed by a chapter (roman or arabic) and optional verses, e.g.:
      'Offb. XII. c.', 'Apoc. XVII. b. 2. 3. 4.', 'Joh. am XV. 15.',
      'beym MatthÃ¤o am XXIV.', 'Daniel im VII. Capitel v. 25.'
    """
    refs = []
    book_alt = '|'.join(sorted(BOOK_MAP.keys(), key=len, reverse=True))
    pat = re.compile(
        r'(?P<book>' + book_alt + r')\s*\.?\s*'
        r'(?:am|im|in|an)?\s*'
        r'(?P<chapter>[IVXLC]+\.?|[0-9]{1,3})'
        r'(?:\s*b\.?)?'
        r'(?:\s*v\.?\s*(?P<verses>[0-9][0-9.,\s]*))?'
        r'(?=\s|\.|,|$)',
        re.IGNORECASE,
    )
    for m in pat.finditer(text):
        book_raw, chap, vers = m.group('book'), m.group('chapter'), m.group('verses')
        key = book_raw.lower().replace('.', '')
        book = BOOK_MAP.get(key)
        chap_clean = chap.rstrip('.')
        chap_n = None
        resolved = False
        if any(c in chap_clean.upper() for c in 'IVXLC'):
            # try candidate readings of OCR-mangled roman numerals
            cands = [chap_clean.upper()]
            if 'L' in chap_clean.upper():
                cands.append(chap_clean.upper().replace('L', 'I'))
            max_chap = BOOK_MAX_CHAP.get(book, 150) if book else 150
            for cand in cands:
                n = roman_to_int(cand)
                if book and 0 < n <= max_chap:
                    chap_n = n
                    resolved = True
                    break
            if chap_n is None:
                chap_n = roman_to_int(chap_clean.upper())
        else:
            try:
                chap_n = int(chap_clean)
            except Exception:
                chap_n = None
            if book and chap_n is not None:
                max_chap = BOOK_MAX_CHAP.get(book, 150)
                if 0 < chap_n <= max_chap:
                    resolved = True
        verse_nums = [int(x) for x in re.findall(r'\d+', vers or '')]
        refs.append({
            'raw': m.group(0),
            'book': book,
            'book_raw': book_raw,
            'chapter': chap_clean,
            'chapter_num': chap_n,
            'verses': verse_nums,
            'resolved': resolved,
        })
    return refs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--source', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--no-header-gate', action='store_true', help='Do not wait for a header; process all non-junk lines as text blocks')
    args = ap.parse_args()

    with open(args.source, 'r', encoding='utf-8') as f:
        raw_lines = f.readlines()

    blocks = []
    bid = 0
    section = 'Vorrede'

    def flush(section, paras, btype):
        nonlocal bid
        text = ' '.join(p for p in paras if p.strip()).strip()
        if not text:
            return
        if not started and btype != 'header':
            return
        bid += 1
        blocks.append({
            'id': bid,
            'section': section,
            'type': btype,
            'text_de': text,
            'refs': detect_refs(text),
            'notes': [],
        })

    cur_paras = []
    cur_type = 'text'
    started = args.no_header_gate  # drop leading archive/title-page garbage until first header

    for line in raw_lines:
        s = line.rstrip('\n')
        if re.match(r'^\s*--- page \d+ ---\s*$', s):
            if cur_paras:
                flush(section, cur_paras, cur_type)
                cur_paras = []
                cur_type = 'text'
            continue
        if ARCHIVE_JUNK.search(s):
            continue
        cs = clean_text(s)
        if not cs:
            # blank line ends a paragraph
            if cur_paras:
                flush(section, cur_paras, cur_type)
                cur_paras = []
                cur_type = 'text'
            continue
        if LINE_NOISE.match(cs) or len(cs) <= 2 or NONLETTER_SHORT.match(cs) or cs in EXACT_JUNK:
            continue

        # section header detection -> flush previous para, emit header block
        is_header = False
        if 'Vorrede' in cs and len(cs) < 60:
            section = 'Vorrede'; is_header = True
        elif re.match(r'^[FS]\.\s*[0-9]+\.', cs):
            section = 'Paragraph ' + cs.split()[1]; is_header = True
        elif ROMAN.match(cs) and len(cs) < 40:
            section = 'Capitel ' + cs.strip('.'); is_header = True

        if is_header:
            started = True
            if cur_paras:
                flush(section, cur_paras, cur_type)
                cur_paras = []
                cur_type = 'text'
            flush(section, [cs], 'header')
        else:
            cur_paras.append(cs)
            cur_type = 'text'

    if cur_paras:
        flush(section, cur_paras, cur_type)

    with open(args.out, 'w', encoding='utf-8') as f:
        for b in blocks:
            f.write(json.dumps(b, ensure_ascii=False) + '\n')

    print(f'wrote {len(blocks)} blocks -> {args.out}')


if __name__ == '__main__':
    main()
