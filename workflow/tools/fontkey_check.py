# Font-key consistency checker: for each transcribed line, count the VERIFIED sorts printed on that line
# (from shape clusters) and compare with what the transcription spells. Flags lines where the text has fewer
# occurrences of a sort's reading than the print shows (e.g. 2 ହି sorts printed, text has 1 ହି -> one was misread).
# Rules come from notes/fontkey/rules.tsv: cluster_ids (comma) <TAB> reading <TAB> status/evidence.
# usage: python3 -I tools/fontkey_check.py P_DIR TEXT.tsv   (TEXT.tsv rows: page, lineA, text[, ...])
import sys, re, numpy as np, unicodedata, subprocess, collections
P, TXT = sys.argv[1], sys.argv[2]
nfc = lambda s: unicodedata.normalize('NFC', s)
rules = []
for r in open(f'{P}/notes/fontkey/rules.tsv', encoding='utf-8'):
    if r.startswith('#') or not r.strip(): continue
    cl, reading, *_ = r.rstrip('\n').split('\t'); rules.append(({int(c.strip().lstrip('C')) for c in cl.split(',')}, nfc(reading)))
ABOVE = {c for cl, rd in rules if rd == 'ର୍' for c in cl}
linemap = {}
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); linemap[(pg, la)] = int(cr.split('-L')[1])
d = np.load(f'{P}/notes/fontkey/blobs.npz'); meta, cid = d['meta'], d['cid']
bounds_cache = {}
def bounds(pg):
    if pg in bounds_cache: return bounds_cache[pg]
    import cv2
    im = cv2.imread(f'{P}/src/pages/p-{pg:02d}.png', cv2.IMREAD_GRAYSCALE); h, w = im.shape
    px = (im < 140).astype(np.int32); top, bot = int(h * 0.02), int(h * 0.955); x0, x1 = int(w * 0.06), int(w * 0.94)
    raw = np.zeros(h); raw[top:bot] = px[top:bot, x0:x1:2].sum(1)
    sm = np.convolve(raw, np.ones(11) / 11, mode='same'); peaks = np.sort(sm[sm > 0]); thr = peaks[int(len(peaks) * 0.9)] * 0.25
    cores, inb = [], False
    for y, v in enumerate(sm):
        if v > thr and not inb: inb, s = True, y
        elif v <= thr and inb:
            inb = False
            if y - s >= 10: cores.append((s, y))
    cuts = [min(range(b1, a2 + 1), key=lambda y: sm[y]) for (a1, b1), (a2, b2) in zip(cores, cores[1:])]
    b = [((cuts[i - 1] if i > 0 else max(top, a - 30)), (cuts[i] if i < len(cuts) else min(bot, bb + 30))) for i, (a, bb) in enumerate(cores)]
    bounds_cache[pg] = b; return b
flags = 0
# several reader lines can share one printed line (a run-over tail set on the same line): check per printed line
rows = collections.OrderedDict()
for r in open(TXT, encoding='utf-8'):
    c = r.rstrip('\n').split('\t')
    if len(c) < 3 or not c[0].strip().lstrip('p').isdigit(): continue
    rows[(int(c[0].strip().lstrip('p')), c[1].strip())] = nfc(c[2])
bycrop = collections.defaultdict(list)
for (pg, la), cn in linemap.items(): bycrop[(int(pg), cn)].append(la)
done = set()
for (pg, la), text in rows.items():
    cn = linemap.get((f'{pg:02d}', la))
    if not cn or (pg, cn) in done: continue
    sib = bycrop[(pg, cn)]
    if any((pg, l) not in rows for l in sib): continue   # part of this printed line is missing from the input: skip
    done.add((pg, cn)); la = '+'.join(sib); text = ' '.join(rows[(pg, l)] for l in sib)
    ya, yb = bounds(pg)[cn - 1]
    # marks printed ABOVE their letter (reph ର୍) sit in the gap over their own line: place them by a point 20 px below
    # their bottom edge, not by their centre (2026-10-27: centre placement credited ଅର୍ଥ's reph to the line above twice)
    ref = lambda i, m: m[2] + m[4] + 20 if int(cid[i]) in ABOVE else m[2] + m[4] / 2
    ids = collections.Counter(int(cid[i]) for i, m in enumerate(meta) if m[0] == pg and ya <= ref(i, m) <= yb)
    for cl, reading in rules:
        printed = sum(ids[k] for k in cl); spelled = sum(text.count(alt) for alt in reading.split('|'))
        if spelled < printed:
            flags += 1; print(f'p{pg:02d} {la}: print has {printed}× sort for "{reading}" (clusters {sorted(cl)}), text spells it {spelled}× :: {text}')
print(f'{flags} flags')
