# Position-aware font check: like fontkey_check.py, but per WORD where the printed line splits into the same number
# of words as the text (gaps between shapes > GAP px). A verified sort printed inside word k must be spelled in token k.
# Catches what the line-level count misses (e.g. କହୁ for printed କହି when ରହି occurs elsewhere in the line).
# Lines whose word counts differ are reported as "unpaired" (use fontkey_check.py for those).
# usage: python3 -I tools/fontkey_words.py P_DIR TEXT.tsv [GAP=12]
import sys, re, collections, unicodedata, numpy as np
P, TXT = sys.argv[1], sys.argv[2]; GAP = int(sys.argv[3]) if len(sys.argv) > 3 else 12
nfc = lambda s: unicodedata.normalize('NFC', s)
d = np.load(f'{P}/notes/fontkey/blobs.npz'); meta, cid = d['meta'], d['cid']
src = open(f'{P}/tools/fontkey_check.py', encoding='utf-8').read()
ns = {'P': P, 'np': np}; exec(src[src.index('bounds_cache = {}'):src.index('flags = 0')], ns); bounds = ns['bounds']
rules = []
for r in open(f'{P}/notes/fontkey/rules.tsv', encoding='utf-8'):
    if r.startswith('#') or not r.strip(): continue
    cl, rd, *_ = r.rstrip('\n').split('\t'); rules.append(({int(c.strip().lstrip('C')) for c in cl.split(',')}, nfc(rd)))
lm = {}; shared = collections.Counter()
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); lm[(pg, la)] = int(cr.split('-L')[1]); shared[(pg, cr)] += 1
PUNCT = {'।', '॥', '|', '||', '-'}
flags = paired = unpaired = 0
for r in open(TXT, encoding='utf-8'):
    c = r.rstrip('\n').split('\t')
    if len(c) < 3 or not c[0].strip().lstrip('p').isdigit(): continue
    pg, la, text = c[0].strip().lstrip('p').zfill(2), c[1].strip(), nfc(c[2])
    if (pg, la) not in lm or shared[(pg, f'p{pg}-L{lm[(pg, la)]:02d}')] > 1: continue
    ya, yb = bounds(int(pg))[lm[(pg, la)] - 1]
    L = sorted([i for i, m in enumerate(meta) if m[0] == int(pg) and ya <= m[2] + m[4] / 2 <= yb], key=lambda i: meta[i][1])
    toks = [t.strip('।॥|-') for t in text.split() if t not in PUNCT]; toks = [t for t in toks if t]
    def split(gap):
        words, w, right = [], [L[0]], meta[L[0]][1] + meta[L[0]][3]
        for b in L[1:]:
            if meta[b][1] - right > gap: words.append(w); w = [b]
            else: w.append(b)
            right = max(right, meta[b][1] + meta[b][3])
        words.append(w)
        return [w for w in words if not all(int(cid[i]) in (0, 1, 2) for i in w)]  # drop danda-only "words"
    words = next((ws for g in (GAP, 10, 14, 16, 8, 18, 20, 22) for ws in [split(g)] if len(ws) == len(toks)), None)
    if words is None: unpaired += 1; continue
    paired += 1
    for k, (w, t) in enumerate(zip(words, toks)):
        ids = collections.Counter(int(cid[i]) for i in w)
        for cl, rd in rules:
            pr = sum(ids[x] for x in cl); sp = sum(t.count(a) for a in rd.split('|'))
            nb = ' '.join(toks[max(0, k - 1):k] + toks[k + 1:k + 2])  # neighbours: a shifted word split puts the sort there
            if sp < pr and not any(a in nb for a in rd.split('|')):
                flags += 1; print(f'p{pg} {la} word {k + 1} "{t}": print has {pr}× "{rd}", word spells {sp}×')
print(f'{flags} flags; {paired} lines checked word by word, {unpaired} unpaired (word counts differ)')
