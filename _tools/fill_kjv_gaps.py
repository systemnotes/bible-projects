#!/usr/bin/env python3
"""fill_kjv_gaps.py — Auto-detect […] gaps that sit inside a KJV quotation.

A gap is "inside a KJV quote" when the words immediately before it match a
contiguous portion of some KJV verse (ending mid-verse) and the words
immediately after it continue that same verse. The fill is then the exact
missing KJV wording between the two anchor points.

Usage:
  python3 -I fill_kjv_gaps.py --book BOOK.md --kjv KJV.txt \
      [--min-before 4] [--min-after 2] [--dry-run] [--apply]
"""
import argparse
import difflib
import os
import re
import sys

GAP = '[…]'  # bracket, U+2026 HORIZONTAL ELLIPSIS, bracket


def norm(s):
    s = s.lower()
    s = re.sub(r'\[[^\]]*\]', ' ', s)      # drop [ye]/[Him]-style brackets
    s = re.sub(r'[*_>"„“”‟()—–:;,.!?]', ' ', s)
    s = re.sub(r"[^a-z0-9' ]+", ' ', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()


def words(s):
    return s.split()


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
            verses.append((ref, text, norm(text)))
    return verses


def match_anchors(before, after, verses, min_before=4, min_after=2):
    """Find (verse, before_idx, after_idx) where before matches verse words
    ending at some point and after continues the same verse right after."""
    bw = words(before)
    aw = words(after)
    hits = []
    for ref, text, nw in verses:
        n = len(nw)
        if n < min_before + min_after:
            continue
        # try every split point
        for i in range(min_before, n - min_after + 1):
            pre = nw[:i]
            post = nw[i:]
            # before-words tail must match pre
            if len(bw) < len(pre):
                continue
            if bw[-len(pre):] != pre:
                continue
            # after-words head must match post
            if len(aw) < len(post):
                k = len(aw)
                if aw[:k] != post[:k]:
                    continue
                # partial after-match: allowed only if it's a real prefix
            else:
                k = len(post)
                if aw[:k] != post:
                    continue
            hits.append((ref, text, i, nw[i:]))
            break  # first (earliest) split for this verse
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--book', required=True)
    ap.add_argument('--kjv', required=True)
    ap.add_argument('--min-before', type=int, default=4)
    ap.add_argument('--min-after', type=int, default=2)
    ap.add_argument('--before-chars', type=int, default=220)
    ap.add_argument('--after-chars', type=int, default=180)
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()

    verses = load_kjv(args.kjv)
    t = open(args.book, encoding='utf-8').read()
    out = []
    n_filled = 0
    pos = 0
    results = []
    while True:
        p = t.find(GAP, pos)
        if p < 0:
            break
        before = t[max(0, p - args.before_chars):p]
        after = t[p + len(GAP):p + len(GAP) + args.after_chars]
        # cut `before` at last sentence-ish boundary that is close to the gap
        hits = match_anchors(norm(before), norm(after), verses,
                             args.min_before, args.min_after)
        results.append((p, before, after, hits))
        pos = p + len(GAP)
    for p, before, after, hits in results:
        print(f'=== gap @{p}')
        print(f'  before: …{before[-90:]!r}')
        print(f'  after : {after[:90]!r}…')
        if hits:
            for ref, text, i, missing in hits[:3]:
                print(f'  HIT {ref}: fill = {missing!r}')
        else:
            print('  no KJV anchor match')
        print()
        n_filled += len(hits)
    print(f'gaps scanned: {len(results)}, with hits: {n_filled}')


if __name__ == '__main__':
    main()
