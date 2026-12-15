# Which letter is this broken glyph? Scores a damaged glyph (a box on a page) against EVERY printed occurrence of each
# candidate letter (clusters from notes/fontkey/rules.tsv), aligning each one within +-6 px, and prints per letter the
# median and best score. Also writes a side-by-side image: the query, then the best-fitting occurrence of each letter.
# Merged 2026-10-27 from the second-look agent's helper (lowA/cov.py), which scored by coverage only.
# Scores: rec = share of the query's ink that the (dilated) occurrence explains; bal = rec minus half the share of
# the occurrence's ink, inside the box, that the query lacks (stops heavy letters winning everything).
# --selftest measures how often each score picks the right letter on known occurrences, intact and with damage.
# usage: python3 -I tools/fit_broken.py P_DIR --at PAGE X0 Y0 X1 Y1 LETTERS OUT.png [--check]  (LETTERS e.g. ଚ,ନ,ତ;
#        --check first reports how reliably the score separates these letters on known occurrences)
#        python3 -I tools/fit_broken.py P_DIR --selftest [N_PER_LETTER=15]
import sys, numpy as np, cv2, random
P = sys.argv[1]
d = np.load(f'{P}/notes/fontkey/blobs.npz'); cid, meta = d['cid'], d['meta']
rules = {}
for l in open(f'{P}/notes/fontkey/rules.tsv', encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    c = l.rstrip('\n').split('\t')
    if len(c) > 1 and '|' not in c[1]:
        for x in c[0].split(','): rules.setdefault(c[1], []).append(int(x.strip().lstrip('C')))
pages = {}
def pg(n):
    if n not in pages: pages[n] = (cv2.imread(f'{P}/src/pages/p-{n:02d}.png', 0) < 128).astype(np.uint8)
    return pages[n]
K = np.ones((3, 3), np.uint8)
def score(q, i):
    # all 13x13 alignments at once with matchTemplate (same sums as the original pixel loop)
    N, x, y, w, h = meta[i]; t = pg(N); H, W = q.shape
    y0, x0 = max(y - 8, 0), max(x - 8, 0)
    R = t[y0:y + 4 + H, x0:x + 4 + W].astype(np.float32)
    if R.shape[0] < H or R.shape[1] < W: return (-9, -9, None)
    Rd = cv2.dilate(R, K); qf = q.astype(np.float32); qd = cv2.dilate(qf, K)
    rec = cv2.matchTemplate(Rd, qf, cv2.TM_CCORR) / max(q.sum(), 1)
    tin = cv2.matchTemplate(R, np.ones_like(qf), cv2.TM_CCORR)
    extra = (tin - cv2.matchTemplate(R, qd, cv2.TM_CCORR)) / np.maximum(tin, 1)
    j = np.unravel_index(np.argmax(rec), rec.shape)
    return (float(rec[j]), float(rec[j] - 0.5 * extra[j]), (y0 + j[0], x0 + j[1], N))
def fit(q, letters, skip=-1):
    out = {}
    for L in letters:
        idx = [i for c in rules.get(L, []) for i in np.where(cid == c)[0] if i != skip]
        s = [score(q, i) for i in idx]
        if s: out[L] = (np.median([a for a, _, _ in s]), max(a for a, _, _ in s), np.median([b for _, b, _ in s]),
                        max(b for _, b, _ in s), max(s, key=lambda z: z[1])[2], len(s))
    return out
if sys.argv[2] == '--selftest':
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 15; random.seed(1)
    letters = [L for L in rules if len(L) == 1 and sum((cid == c).sum() for c in rules[L]) >= 8]
    hit = {k: 0 for k in ('rec_int', 'bal_int', 'rec_dmg', 'bal_dmg')}; tot = 0
    for L in letters:
        idx = [i for c in rules[L] for i in np.where(cid == c)[0]]
        for i in random.sample(idx, min(n, len(idx))):
            N, x, y, w, h = meta[i]; q = pg(N)[y - 2:y + h + 2, x - 2:x + w + 2].copy()
            dmg = q.copy(); side = random.choice('lrtb')
            if side == 'l': dmg[:, :dmg.shape[1] * 2 // 5] = 0
            if side == 'r': dmg[:, dmg.shape[1] * 3 // 5:] = 0
            if side == 't': dmg[:dmg.shape[0] * 2 // 5] = 0
            if side == 'b': dmg[dmg.shape[0] * 3 // 5:] = 0
            for tag, qq in (('int', q), ('dmg', dmg)):
                r = fit(qq, letters, skip=i)
                hit['rec_' + tag] += max(r, key=lambda k: r[k][0]) == L
                hit['bal_' + tag] += max(r, key=lambda k: r[k][2]) == L
            tot += 1
    print(f'{tot} known occurrences, {len(letters)} letters ({"".join(letters)}); top-1 right (median score):')
    for k, v in hit.items(): print(f'  {k}: {v}/{tot} = {100 * v / tot:.0f}%')
    sys.exit()
CHECK = '--check' in sys.argv
if CHECK: sys.argv.remove('--check')
_, _, n, x0, y0, x1, y1, letters, out = sys.argv[1:10]
if CHECK:   # reliability of THIS comparison: some letters contain others (ହି = ହ + tail, ବ = ଚ + stroke) and tie
    print('reliability on known occurrences (rec score; "=" is a tie):')
    for L in letters.split(','):
        idx = [i for c in rules.get(L, []) for i in np.where(cid == c)[0]][:10]; picks = []
        for i in idx:
            N_, x_, y_, w_, h_ = meta[i]; q_ = pg(N_)[y_ - 2:y_ + h_ + 2, x_ - 2:x_ + w_ + 2]; r_ = fit(q_, letters.split(','), skip=i)
            best = max(r_.values(), key=lambda v: v[0])[0]; top = [k for k, v in r_.items() if v[0] == best]
            picks.append(top[0] if len(top) == 1 else '=')
        print(f'  known {L} ({len(idx)}): right {picks.count(L)}, tie {picks.count("=")}, wrong {len(idx) - picks.count(L) - picks.count("=")}')
n, x0, y0, x1, y1 = map(int, (n, x0, y0, x1, y1)); q = pg(n)[y0:y1, x0:x1]
r = fit(q, letters.split(','))
tiles = [q]
for L, (mr, xr, mb, xb, pos, k) in sorted(r.items(), key=lambda z: -z[1][2]):
    print(f'{L}: bal median {mb:.2f} best {xb:.2f} | rec median {mr:.2f} best {xr:.2f} | {k} occurrences')
    yy, xx, N = pos; tiles.append(pg(N)[yy:yy + q.shape[0], xx:xx + q.shape[1]])
gap = np.zeros((q.shape[0], 6), np.uint8)
img = np.hstack([np.hstack([t, gap]) for t in tiles])
cv2.imwrite(out, cv2.resize((1 - img) * 255, None, fx=5, fy=5, interpolation=cv2.INTER_NEAREST))
print('image: query, then the best occurrence of each letter in the order above ->', out)
