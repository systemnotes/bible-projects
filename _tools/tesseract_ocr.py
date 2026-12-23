#!/usr/bin/env python3
"""tesseract_ocr.py — re-OCR a scanned PDF page-by-page with Tesseract.

Renders each page at high DPI and OCRs it (default: Fraktur+German+Greek+Latin),
writing per-page text and one combined file with '--- page N ---' markers.

Usage:
  python3 -I tesseract_ocr.py --pdf scan.pdf --outdir _derived/ocr_tess \
      --combined _derived/Revelation_de_tesseract.txt --dpi 300 \
      --lang deu+Fraktur+grc+lat --psm 6 --workers 4
"""
import argparse, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor

def ocr_page(args):
    pdf, pnum, dpi, lang, psm, outdir, timeout = args
    tmpd = tempfile.mkdtemp(prefix='ocr_')
    base = os.path.join(tmpd, f'p{pnum:03d}')
    try:
        subprocess.run(['pdftoppm', '-f', str(pnum), '-l', str(pnum), '-r', str(dpi),
                        '-gray', '-singlefile', pdf, base], capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return (pnum, '[OCR timeout: render]')
    img = base + '.pgm'
    if not os.path.exists(img):
        img = base + '.png'
    if not os.path.exists(img):
        return (pnum, '')
    try:
        subprocess.run(['tesseract', img, base, '-l', lang, '--psm', str(psm)],
                       capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return (pnum, '[OCR timeout: tesseract]')
    txt = ''
    if os.path.exists(base + '.txt'):
        txt = open(base + '.txt', encoding='utf-8', errors='replace').read()
        open(os.path.join(outdir, f'page_{pnum:03d}.txt'), 'w', encoding='utf-8').write(txt)
    for f in os.listdir(tmpd):
        os.remove(os.path.join(tmpd, f))
    os.rmdir(tmpd)
    return (pnum, txt)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pdf', required=True)
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--combined', required=True)
    ap.add_argument('--dpi', type=int, default=300)
    ap.add_argument('--lang', default='deu+Fraktur+grc+lat')
    ap.add_argument('--psm', default='6')
    ap.add_argument('--workers', type=int, default=3)
    ap.add_argument('--timeout', type=int, default=180)
    ap.add_argument('--first', type=int, default=1)
    ap.add_argument('--last', type=int, default=0)
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    # page count
    info = subprocess.run(['pdfinfo', args.pdf], capture_output=True, text=True).stdout
    npages = 0
    for line in info.splitlines():
        if line.startswith('Pages:'):
            npages = int(line.split()[-1])
    last = args.last or npages
    jobs = [(args.pdf, p, args.dpi, args.lang, args.psm, args.outdir, args.timeout)
            for p in range(args.first, last + 1)]

    results = {}
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for i, (pnum, txt) in enumerate(ex.map(ocr_page, jobs), 1):
            results[pnum] = txt
            if i % 10 == 0:
                print(f'{i}/{len(jobs)} pages done', flush=True)

    with open(args.combined, 'w', encoding='utf-8') as f:
        for pnum in range(args.first, last + 1):
            f.write(f'\n--- page {pnum} ---\n')
            f.write(results.get(pnum, ''))
    print(f'wrote {args.combined} ({last - args.first + 1} pages)')

if __name__ == '__main__':
    main()
