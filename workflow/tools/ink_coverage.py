# Find printed rows that no transcribed line accounts for (running heads, page numbers, footers, imprints).
# Rows = groups of shape pieces (notes/fontkey/blobs.npz) by vertical centre; each row is matched to the line crop
# (notes/linemap.tsv -> lines_v2 crop number) whose band holds it. Rows whose band has no transcribed line are reported.
# (The line bands tile the page, so "outside every band" never happens; what matters is a band no reader line maps to.)
# Found need: the printer's imprint at the foot of p14 was missing from text and translation (audit, 2026-10-27).
# usage: python3 -I tools/ink_coverage.py P_DIR
import sys, re, numpy as np, collections
P = sys.argv[1]
d = np.load(f'{P}/notes/fontkey/blobs.npz'); meta = d['meta']
src = open(f'{P}/tools/fontkey_check.py', encoding='utf-8').read(); ns = {'P': P, 'np': np}
exec(src[src.index('bounds_cache = {}'):src.index('flags = 0')], ns); bounds = ns['bounds']
mapped = collections.defaultdict(set)
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); mapped[int(pg)].add(int(cr.split('-L')[1]))
for pg in sorted(set(int(m[0]) for m in meta)):
    bands = bounds(pg); s = meta[meta[:, 0] == pg]
    for i, (a, b) in enumerate(bands, 1):
        if i in mapped[pg]: continue
        inb = [m for m in s if a <= m[2] + m[4] / 2 <= b]
        if len(inb) < 3: continue
        xs = [m[1] for m in inb] + [m[1] + m[3] for m in inb]
        print(f'p{pg:02d} crop L{i:02d} (y {a}-{b}): {len(inb)} pieces, x {min(xs)}-{max(xs)}, no transcribed line maps here'
              + ('  [first band: heading?]' if i == 1 else '  [last band: footer/imprint?]' if i == len(bands) else ''))
