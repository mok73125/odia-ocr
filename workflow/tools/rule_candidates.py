# Which UNRULED shape clusters are ready for a sheet look? For each wanted reading, lists clusters whose trusted words
# (notes/fontkey/cluster_words.tsv; rerun tools/cluster_words.py first) contain that reading in >= MIN share of
# occurrences, biggest first, with the shape_grid command to render the sheet. Written 2026-10-27 after doing this by
# hand twice. A high share is NOT a ruling: tonight C61 was 11/11 by words yet held 3 ଚ among 25; always look at the sheet.
# usage: python3 -I tools/rule_candidates.py P_DIR [READINGS e.g. ଚ,ଜ,ଧ | ALL] [MIN=0.9] [MIN_OCC=3]
import sys, re, collections
P = sys.argv[1]; want = sys.argv[2] if len(sys.argv) > 2 else 'ALL'
MIN = float(sys.argv[3]) if len(sys.argv) > 3 else 0.9; MINOCC = int(sys.argv[4]) if len(sys.argv) > 4 else 3
ruled = set()
for l in open(f'{P}/notes/fontkey/rules.tsv', encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    for x in l.split('\t')[0].split(','): ruled.add(x.strip())
rows = []
for l in open(f'{P}/notes/fontkey/cluster_words.tsv', encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if len(c) < 2 or c[0].lstrip('?') in ruled: continue
    ws = []
    for t in c[1].split(', '):
        m = re.match(r'(.+?)×(\d+)$', t); ws.append((m.group(1), int(m.group(2))) if m else (t, 1))
    rows.append((c[0].lstrip('?'), ws))
if want == 'ALL':  # every single letter (consonant/vowel) in the book's trusted words
    want = sorted({ch for _, ws in rows for w, _ in ws for ch in w if 'ଅ' <= ch <= 'ହ' or ch in 'ଡ଼ଢ଼ୟ'})
else: want = want.split(',')
for L in want:
    out = []
    for cl, ws in rows:
        n = sum(k for _, k in ws); h = sum(k for w, k in ws if L in w)
        if n >= MINOCC and h / n >= MIN: out.append((n, h, cl, [w for w, _ in ws][:5]))
    for n, h, cl, ex in sorted(out, reverse=True)[:4]:
        print(f'{L}\t{cl}\t{h}/{n}\t{", ".join(ex)}\tpython3 -I tools/shape_grid.py {P} {cl} OUT.png 20')
