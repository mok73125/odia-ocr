# Index: for every shape cluster, the words it occurs in, taken from TRUSTED text only (gold + lines both readers agree on
# + agent-settled high-confidence lines), using the word-by-word pairing of tools/fontkey_words.py.
# Lets a checker see "?C283 occurs in ଯେ, ଯେତେ, ପରମ..." without running shape_search. Writes notes/fontkey/cluster_words.tsv
# usage: python3 -I tools/cluster_words.py P_DIR
import sys, re, glob, collections, unicodedata, numpy as np
P = sys.argv[1]; nfc = lambda s: unicodedata.normalize('NFC', ' '.join(s.split()))
d = np.load(f'{P}/notes/fontkey/blobs.npz'); meta, cid = d['meta'], d['cid']
src = open(f'{P}/tools/fontkey_check.py', encoding='utf-8').read(); ns = {'P': P, 'np': np}
exec(src[src.index('bounds_cache = {}'):src.index('flags = 0')], ns); bounds = ns['bounds']
lm = {}; shared = collections.Counter()
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); lm[(pg, la)] = int(cr.split('-L')[1]); shared[(pg, cr)] += 1
text = {}
plain = lambda s: re.sub(r'\{\?([^|}]*)[^}]*\}', r'\1', s)
for f in glob.glob(f'{P}/witness/Ar/p*.txt'):
    pg = f[-6:-4]; B = {}
    for l in open(f.replace('/Ar/', '/Br/'), encoding='utf-8'):
        m = re.match(r'(L\d+) (.*)', l)
        if m: B[m.group(1)] = m.group(2)
    for l in open(f, encoding='utf-8'):
        m = re.match(r'(L\d+) (.*)', l)
        if m and '{' not in m.group(2) and nfc(m.group(2)) == nfc(B.get(m.group(1), '{')): text[(pg, m.group(1))] = nfc(m.group(2))
try:
    for l in open(f'{P}/witness/J/settled.tsv', encoding='utf-8'):
        c = l.rstrip('\n').split('\t')
        # any settled row overrides the readers' agreement (fix 2026-10-27: agreed-but-later-corrected text such as
        # ଲେଇ/ଅର୍ଜୁନ survived when the settled row was medium/low); only high settled text is used as trusted
        if c[3] == 'high': text[(c[0], c[1])] = nfc(c[2])
        else: text.pop((c[0], c[1]), None)
except FileNotFoundError: pass
for l in open(f'{P}/gold/final.tsv', encoding='utf-8'):
    c = l.split('\t')
    if c[3] != 'low': text[(c[0], c[1])] = nfc(c[2])
idx = collections.defaultdict(collections.Counter); used = 0
for (pg, la), t in text.items():
    if (pg, la) not in lm or shared[(pg, f'p{pg}-L{lm[(pg, la)]:02d}')] > 1: continue
    ya, yb = bounds(int(pg))[lm[(pg, la)] - 1]
    L = sorted([i for i, m in enumerate(meta) if m[0] == int(pg) and ya <= m[2] + m[4] / 2 <= yb], key=lambda i: meta[i][1])
    toks = [x.strip('।॥|-') for x in t.split() if x not in ('।', '॥', '|', '||', '-')]; toks = [x for x in toks if x]
    if not L: continue
    def split(gap):
        ws, w, right = [], [L[0]], meta[L[0]][1] + meta[L[0]][3]
        for b in L[1:]:
            if meta[b][1] - right > gap: ws.append(w); w = [b]
            else: w.append(b)
            right = max(right, meta[b][1] + meta[b][3])
        ws.append(w); return [w for w in ws if not all(int(cid[i]) in (0, 1, 2) for i in w)]
    words = next((ws for g in (12, 10, 14, 16, 8, 18, 20, 22) for ws in [split(g)] if len(ws) == len(toks)), None)
    if words is None: continue
    used += 1
    for w, tok in zip(words, toks):
        for i in w: idx[int(cid[i])][tok] += 1
with open(f'{P}/notes/fontkey/cluster_words.tsv', 'w', encoding='utf-8') as f:
    for c in sorted(idx): f.write(f'C{c}\t' + ', '.join(f'{w}×{n}' if n > 1 else w for w, n in idx[c].most_common(8)) + '\n')
print(f'{used} trusted lines indexed; {len(idx)} clusters have word contexts')
