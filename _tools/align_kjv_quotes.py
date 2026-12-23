#!/usr/bin/env python3
"""align_kjv_quotes.py — Stage: KJV quote alignment for an English translation.

Scans an English text for quoted Bible passages, fuzzy-matches them against
kjv.txt, and replaces strong matches with the exact KJV text + citation.
Weak matches (ratio >= LOWER) are reported as suggestions (not replaced).

Usage:
  python3 -I align_kjv_quotes.py --source SOURCE.txt --kjv KJV.txt \
      --out OUT.md --lower 0.78 --report REPORT.jsonl
"""
import argparse
import os
import difflib
import json
import re

KJV_DEFAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sources','raw','kjv.txt')
QUOTE_RE = re.compile(r'["“„]([^"“”„]{25,1500})["”‟]')


def norm(s):
    s = s.lower()
    s = re.sub(r'\[|\]|\(|\)', ' ', s)
    s = re.sub(r"[^a-z0-9' ]+", ' ', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()


def load_kjv(path):
    verses = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line:
                continue
            parts = line.split('\t', 1)
            if len(parts) < 2:
                continue
            ref, text = parts[0].strip(), parts[1].strip()
            if re.match(r'((?:\d\s+)?[A-Za-z]+)\s+\d+:\d+', ref):
                verses.append((ref, text))
    return verses


def build_shingle_index(verses):
    idx = {}
    for i, (ref, text) in enumerate(verses):
        toks = norm(text).split()
        for a, b in zip(toks, toks[1:]):
            idx.setdefault((a, b), set()).add(i)
    return idx


def candidates_for_span(span_norm, idx, max_cand=50):
    toks = span_norm.split()
    score = {}
    for a, b in zip(toks, toks[1:]):
        for i in idx.get((a, b), ()):
            score[i] = score.get(i, 0) + 1
    return [i for i, _ in sorted(score.items(), key=lambda kv: -kv[1])[:max_cand]]


def best_match(span, verses, idx):
    sn = norm(span)
    if len(sn.split()) < 5:
        return None
    best = None
    for i in candidates_for_span(sn, idx):
        ref, text = verses[i]
        ratio = difflib.SequenceMatcher(None, sn, norm(text)).ratio()
        if best is None or ratio > best[0]:
            best = (ratio, ref, text)
    if best and best[0] >= 0.5:  # candidate found; threshold applied by caller
        return best
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--source', required=True)
    ap.add_argument('--kjv', default=KJV_DEFAULT)
    ap.add_argument('--out', required=True)
    ap.add_argument('--lower', type=float, default=0.78, help='min ratio to replace with KJV')
    ap.add_argument('--report', default=None)
    ap.add_argument('--source-lower', type=float, default=0.5,
                    help='min ratio for a match to be reported at all')
    args = ap.parse_args()

    verses = load_kjv(args.kjv)
    idx = build_shingle_index(verses)
    src = open(args.source, encoding='utf-8').read()

    stats = {'checked': 0, 'aligned': 0, 'suggested': 0, 'unmatched': 0}
    report = []

    def repl(m):
        stats['checked'] += 1
        span = m.group(1)
        hit = best_match(span, verses, idx)
        if not hit:
            stats['unmatched'] += 1
            report.append({'kind': 'unmatched', 'orig': span[:150]})
            return m.group(0)
        ratio, ref, text = hit
        if ratio >= args.lower:
            stats['aligned'] += 1
            report.append({'kind': 'aligned', 'ref': ref, 'ratio': round(ratio, 3),
                           'orig': span[:150]})
            return f'**"{text}"** (KJV: {ref})'
        else:
            stats['suggested'] += 1
            report.append({'kind': 'suggested', 'ref': ref, 'ratio': round(ratio, 3),
                           'orig': span[:150]})
            return m.group(0)

    out = QUOTE_RE.sub(repl, src)

    with open(args.out, 'w', encoding='utf-8') as f:
        f.write(out)
    if args.report:
        with open(args.report, 'w', encoding='utf-8') as f:
            for r in report:
                f.write(json.dumps(r) + '\n')
    print(f"checked={stats['checked']} aligned={stats['aligned']} suggested={stats['suggested']} unmatched={stats['unmatched']}")


if __name__ == '__main__':
    main()
