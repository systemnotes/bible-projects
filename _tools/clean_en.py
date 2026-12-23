#!/usr/bin/env python3
"""clean_en.py — clean an English (or machine-translated) text file:
- drop archive.org/Google chrome and leading garbled fragments
- drop lines that are pure OCR noise (short, slash-separated, pure ellipsis)
- normalize repeated heading markers ("Preface." etc.)
- emit the clean text (and a sidecar of removed lines for the notes)
"""
import sys, re, json

def is_garbage_line(line):
    s = line.strip()
    if not s:
        return True
    if s.startswith('...') and len(s) <= 60 and s.count(' ') <= 2:
        return True
    if re.match(r'^([0-9]+\s*|\.\s*|\.\.\.?\s*)$', s):
        return True
    # slash-separated fragments (OCR of hard-wrapped scan lines)
    if '/' in s and len(s) < 100 and not re.search(r'[A-Za-z]{4}', s.split('/')[0] or ''):
        return True
    # short lines with no vowels / mostly symbols
    letters = re.sub(r'[^A-Za-z]', '', s)
    if len(letters) <= 6 and len(s) <= 20:
        return True
    return False

def clean(path, out, notes_path):
    lines = open(path, encoding='utf-8').read().splitlines()
    # find first content line: contains "I have chosen" or "I have" or "Behold" with real sentence
    start = 0
    for i, l in enumerate(lines):
        if 'I have chosen' in l or ('Now I have chosen' in l) or ('Preface.' in l and len(l) > 50):
            start = i
            break
    else:
        start = 0
    kept = []
    removed = []
    for l in lines[start:]:
        if is_garbage_line(l):
            removed.append(l)
            continue
        kept.append(l)
    # collapse repeated standalone heading lines like "Preface." (short)
    text = '\n'.join(kept)
    # remove lines that are just an English heading word repeated (e.g., "Preface.")
    text = re.sub(r'(?m)^\s*Preface\.\s*$', '', text)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(text)
    with open(notes_path, 'w', encoding='utf-8') as f:
        for r in removed:
            f.write(r + '\n')
    print(f'kept {len(kept)} lines -> {out}; removed {len(removed)} garbage lines')

if __name__ == '__main__':
    clean(sys.argv[1], sys.argv[2], sys.argv[3])
