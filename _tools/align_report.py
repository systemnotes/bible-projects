#!/usr/bin/env python3
"""align_report.py — for each block, report detected verse refs and whether
each resolves to a KJV verse in kjv.txt. Also prints the KJV verse text for
resolved refs. Output markdown with per-block notes."""
import json, re, sys, argparse
import os

KJV_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sources','raw','kjv.txt')
BOOK_ALIASES = {
 'offb':'Revelation','offenbarung':'Revelation','apoc':'Revelation',
 'joh':'John','johannes':'John','matt':'Matthew','matthäus':'Matthew','matthaus':'Matthew',
 'luc':'Luke','lukas':'Luke','mar':'Mark','markus':'Mark','gen':'Genesis','ges':'Genesis',
 'micha':'Micah','michæ':'Micah','esa':'Isaiah','jesaja':'Isaiah','jer':'Jeremiah','jeremia':'Jeremiah',
 'dan':'Daniel','hosea':'Hosea','joel':'Joel','amos':'Amos','zachar':'Zechariah','maleach':'Malachi',
 'psalm':'Psalms','pſalm':'Psalms','ephes':'Ephesians','epheser':'Ephesians',
 'röm':'Romans','romer':'Romans','römer':'Romans','cor':'Corinthians','korinther':'Corinthians',
 'galat':'Galatians','galater':'Galatians','hebr':'Hebrews','hebräer':'Hebrews',
 'petr':'Peter','petrus':'Peter','jacobi':'James','jakobus':'James','jud':'Jude','judas':'Jude'}

def roman_to_int(r):
    r=r.upper().rstrip('.'); vals={'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}
    t=0;prev=0
    for ch in reversed(r):
        v=vals.get(ch,0); t+= v if v>=prev else -v; prev=v
    return t

def load_index(path):
    idx={}
    for line in open(path,encoding='utf-8'):
        line=line.rstrip('\n')
        if not line: continue
        parts=line.split('\t',1)
        if len(parts)<2: continue
        m=re.match(r'((?:\d\s+)?[A-Za-z]+)\s+(\d+):(\d+)', parts[0].strip())
        if not m: continue
        b=m.group(1).lower(); c=int(m.group(2)); v=int(m.group(3))
        idx.setdefault(b,{})[(c,v)]=parts[1].strip()
    return idx

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--blocks',required=True)
    ap.add_argument('--kjv',default=KJV_PATH)
    ap.add_argument('--out',required=True)
    args=ap.parse_args()

    idx=load_index(args.kjv)
    blocks=[json.loads(l) for l in open(args.blocks,encoding='utf-8')]

    lines=[]
    lines.append("# Alignment report: German verse refs -> KJV")
    lines.append("")
    lines.append("Source: Revelation_de.txt")
    lines.append("Generated: (today)")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    total_refs=0; total_resolved=0; unres=[]
    for b in blocks:
        for r in b.get('refs',[]):
            total_refs+=1
            if r['resolved']:
                total_resolved+=1
            else:
                unres.append((b['id'], r['raw']))
    lines.append(f"- refs found: {total_refs}")
    lines.append(f"- refs resolved to KJV: {total_resolved}")
    lines.append(f"- refs NOT resolved: {total_refs-total_resolved}")
    lines.append("")

    lines.append("## Per-block detail")
    lines.append("")
    for b in blocks:
        refs=b.get('refs',[])
        if not refs: continue
        lines.append(f"### Block {b['id']} (section: {b.get('section','')})")
        lines.append("")
        for r in refs:
            raw=r['raw']
            if r['resolved']:
                book=r['book']; chap=r['chapter_num']
                bk=book.lower()
                if bk=='corinthians': bk='1 corinthians'
                if bk=='peter': bk='1 peter'
                vers=r.get('verses',[])
                kjv_lines=[]
                if vers:
                    for v in vers:
                        t=idx.get(bk,{}).get((chap,v))
                        kjv_lines.append(f"{book} {chap}:{v} — {t if t else '[MISSING]'}")
                else:
                    t=idx.get(bk,{}).get((chap,1))
                    kjv_lines.append(f"{book} {chap}:1 — {t if t else '[MISSING]'}")
                lines.append(f"- REF: {raw}  →  resolved")
                for kl in kjv_lines:
                    lines.append(f"  {kl}")
            else:
                lines.append(f"- REF: {raw}  →  UNRESOLVED (book={r['book']}, chapter={r['chapter']})")
                lines.append(f"  [NOTE: cannot align]")
        lines.append("")

    open(args.out,'w',encoding='utf-8').write("\n".join(lines)+"\n")
    print(f"wrote {args.out}")
    print(f"total refs={total_refs} resolved={total_resolved} unresolved={total_refs-total_resolved}")

if __name__=='__main__':
    main()
