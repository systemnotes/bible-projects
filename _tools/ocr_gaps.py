#!/usr/bin/env python3
"""ocr_gaps.py — identify PDF pages whose OCR text is poor, so a human can
check the original scan. Renders page images and emits a Markdown report.

Usage:
  python3 -I ocr_gaps.py --pdf scan.pdf --out _derived/ocr_gaps_report.md \
      --imgdir _derived/gaps_pages --dpi 130 --worst 45
"""
import argparse, re, subprocess, os

GERMAN_VOWELS = set('aeiouäöüyAEIOUÄÖÜY')
FUNCTION_WORDS = {'der','die','das','und','zu','in','von','mit','dem','den','ein','eine',
                  'auf','ist','nicht','ſich','sich','des','als','auch','ſo','so','daß','dass',
                  'werden','wird','hat','habe','ſey','ſeyn','nach','aber','ſie','sie','er','es'}

def page_score(text):
    """Return (score 0..1, num_tokens, german_ratio). Higher score = better OCR."""
    toks = re.findall(r"[A-Za-zÄÖÜäöüßſ]+", text)
    if not toks:
        return 0.0, 0, 0.0
    # tokens that look like real words: contain a vowel, length >= 3
    real = [t for t in toks if len(t) >= 3 and (set(t) & GERMAN_VOWELS)]
    ratio = len(real) / len(toks)
    # bonus if function words present (sign of coherent German)
    fw = sum(1 for t in toks if t in FUNCTION_WORDS)
    fw_ratio = fw / len(toks)
    score = 0.6 * ratio + 0.4 * min(1.0, fw_ratio * 8)
    return score, len(toks), ratio

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pdf', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--imgdir', required=True)
    ap.add_argument('--dpi', type=int, default=130)
    ap.add_argument('--worst', type=int, default=45)
    args = ap.parse_args()

    os.makedirs(args.imgdir, exist_ok=True)
    txt = subprocess.run(['pdftotext', args.pdf, '-'], capture_output=True, text=True).stdout
    pages = txt.split('\f')

    scored = []
    for i, p in enumerate(pages):
        if not p.strip():
            continue
        s, n, r = page_score(p)
        scored.append((s, n, r, i + 1, p))

    # worst pages by score (low = bad), excluding near-empty pages
    bad = [x for x in scored if x[1] >= 60 and x[0] < 0.78]
    bad.sort(key=lambda x: x[0])
    worst = bad[:args.worst]

    lines = ['# OCR gaps report — pages to verify manually', '',
             f'Source PDF: `{args.pdf}`', '',
             'Pages below are sorted worst-first. For each, open the rendered image to read the',
             'original Fraktur text. Greek/Latin words (e.g. μυστήριον, Latin phrases) are often',
             'dropped by the OCR entirely — check those spots against the image.', '']
    def printed_num(p):
        m = re.search(r'\((\d{1,3})\)', p[:200])
        return int(m.group(1)) if m else None

    # infer the offset (PDF page - printed page) from pages that do show a number
    offs = {}
    for s0, n0, r0, pn0, p0 in scored:
        pn = printed_num(p0)
        if pn:
            offs[pn0 - pn] = offs.get(pn0 - pn, 0) + 1
    offset = max(offs, key=offs.get) if offs else 20

    def printed_of(pnum, p):
        pn = printed_num(p)
        if pn:
            return pn
        v = pnum - offset
        return v if 0 < v else '?'

    lines.append('| PDF page | printed page | OCR score | tokens | image | surrounding text |')
    lines.append('|---|---|---|---|---|---|')
    for s0, n0, r0, pnum, p in worst:
        img = f'{args.imgdir}/p{pnum:03d}.png'
        clean = re.sub(r'\s+', ' ', p.strip())[:90].replace('|', ' ')
        lines.append(f'| {pnum} | {printed_of(pnum, p)} | {s0:.2f} | {n0} | {os.path.basename(img)} | {clean} |')

    lines.append('')
    lines.append('*(Printed page is the number in parentheses at the top of the scan. Where OCR did not')
    lines.append('capture it, it is inferred as PDF page − %d.)*' % offset)
    lines.append('')
    lines.append('## Per-page snippets (worst 25)')
    lines.append('')
    for s0, n0, r0, pnum, p in worst[:25]:
        clean = re.sub(r'\s+', ' ', p.strip())[:700]
        lines.append(f'### PDF page {pnum} (printed page {printed_of(pnum, p)}, score {s0:.2f}) — `{args.imgdir}/p{pnum:03d}.png`')
        lines.append('')
        lines.append('> ' + clean)
        lines.append('')

    open(args.out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

    # render images for the worst pages
    rendered = 0
    for s, n, r, pnum, p in worst:
        img = f'{args.imgdir}/p{pnum:03d}'
        if not os.path.exists(img + '.png'):
            subprocess.run(['pdftoppm', '-f', str(pnum), '-l', str(pnum),
                            '-r', str(args.dpi), '-png', '-singlefile', args.pdf, img],
                           capture_output=True)
            rendered += 1
    print(f'wrote {args.out}; rendered {rendered} page images to {args.imgdir}')

if __name__ == '__main__':
    main()
