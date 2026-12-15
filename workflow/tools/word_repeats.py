# Repeated printed words: words printed with the SAME sequence of type sorts must read the same.
# 1) splits each print line into words (horizontal gaps between shapes), keyed by their shape-cluster sequence;
# 2) pairs them 1:1 with a witness's words for that line (only when the word counts match — otherwise skipped);
# 3) per key: if the witness spells the same printed word differently -> CONFLICT (at least one is wrong);
#    if one copy is certain and another has a doubt mark -> PROPOSAL (fill the doubt from the certain copy).
# usage: python3 -I tools/word_repeats.py P_DIR WITNESS_DIR [GAP=12]
import sys, re, glob, os, collections, unicodedata, numpy as np
P, WD = sys.argv[1], sys.argv[2]; GAP = int(sys.argv[3]) if len(sys.argv) > 3 else 12
nfc = lambda s: unicodedata.normalize('NFC', s)
d = np.load(f'{P}/notes/fontkey/blobs.npz'); meta, cid = d['meta'], d['cid']
src = open(f'{P}/tools/fontkey_check.py', encoding='utf-8').read()
ns = {'P': P, 'np': np}; exec(src[src.index('bounds_cache = {}'):src.index('flags = 0')], ns); bounds = ns['bounds']
linemap = {}
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); linemap[(pg, la)] = int(cr.split('-L')[1])
def print_words(pg, cn):
    ya, yb = bounds(pg)[cn - 1]
    L = sorted([i for i, m in enumerate(meta) if m[0] == pg and ya <= m[2] + m[4] / 2 <= yb], key=lambda i: meta[i][1])
    if not L: return []
    # drop marks above/below the line body (vowel signs, nukta) from gap logic but keep them in the key by x order
    words, w, right = [], [L[0]], meta[L[0]][1] + meta[L[0]][3]
    for b in L[1:]:
        if meta[b][1] - right > GAP: words.append(w); w = [b]
        else: w.append(b)
        right = max(right, meta[b][1] + meta[b][3])
    words.append(w)
    return [tuple(int(cid[i]) for i in w) for w in words]
groups = collections.defaultdict(list); paired = skipped = 0
for f in sorted(glob.glob(f'{WD}/p*.txt')):
    pg = os.path.basename(f)[1:3]
    for line in open(f, encoding='utf-8'):
        m = re.match(r'(L\d+) (.*)', line.rstrip('\n'))
        if not m or (pg, m.group(1)) not in linemap: continue
        toks = [t for t in nfc(m.group(2)).split() if t not in ('।', '॥', '|', '||')]
        toks = [t.rstrip('।॥-') for t in toks]
        pw = [k for k in print_words(int(pg), linemap[(pg, m.group(1))]) if len(k) >= 2]
        if len(pw) != len(toks): skipped += 1; continue
        paired += 1
        # sanity: a printed word's shape count must be plausible for the token (guards against shifted pairing)
        nchars = lambda t: len(re.sub(r'\{\?([^|}]*)[^}]*\}', r'\1', t))
        if any(not (0.4 <= len(k) / max(1, nchars(t)) <= 2.0) for k, t in zip(pw, toks)): skipped += 1; paired -= 1; continue
        for k, t in zip(pw, toks):
            if len(k) >= 3: groups[k].append((pg, m.group(1), t))
print(f'lines paired {paired}, skipped (word count mismatch) {skipped}')
conf = prop = 0
for k, occ in groups.items():
    if len(occ) < 2: continue
    sure = {t for _, _, t in occ if '{' not in t}; doubt = [o for o in occ if '{' in o[2]]
    if len(sure) > 1:
        conf += 1; print(f'CONFLICT {len(occ)}x same print: ' + '; '.join(f'p{p} {l} {t}' for p, l, t in occ))
    elif len(sure) == 1 and doubt:
        s = next(iter(sure))
        for p, l, t in doubt: prop += 1; print(f'PROPOSAL p{p} {l}: {t} -> {s}  (same print as {len(occ) - len(doubt)} certain copies)')
print(f'{conf} conflicts, {prop} proposals')
