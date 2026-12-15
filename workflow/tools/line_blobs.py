# Adjudication aid: draw a line crop with each ink shape labelled by its shape-cluster id (from fontkey),
# so a disputed letter can be looked up with shape_search.py --cluster Cn (all its other occurrences).
# usage: python3 -I tools/line_blobs.py P_DIR PAGE CROP_NUM OUT.png      e.g. 03 3 -> crop p03-L03
import sys, numpy as np, cv2
P, pg, cn, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
im = cv2.imread(f'{P}/src/pages/p-{pg:02d}.png', cv2.IMREAD_GRAYSCALE); h, w = im.shape
# recompute line bounds exactly as tools/segment.py does
px = (im < 140).astype(np.int32); top, bot = int(h * 0.02), int(h * 0.955); x0, x1 = int(w * 0.06), int(w * 0.94)
raw = np.zeros(h); raw[top:bot] = px[top:bot, x0:x1:2].sum(1)
k = 5; sm = np.convolve(raw, np.ones(2 * k + 1) / (2 * k + 1), mode='same')
peaks = np.sort(sm[sm > 0]); ref = peaks[int(len(peaks) * 0.9)]; thr = ref * 0.25
cores, inb = [], False
for y, v in enumerate(sm):
    if v > thr and not inb: inb, s = True, y
    elif v <= thr and inb:
        inb = False
        if y - s >= 10: cores.append((s, y))
cuts = [min(range(b1, a2 + 1), key=lambda y: sm[y]) for (a1, b1), (a2, b2) in zip(cores, cores[1:])]
bounds = [((cuts[i - 1] if i > 0 else max(top, a - 30)), (cuts[i] if i < len(cuts) else min(bot, b + 30))) for i, (a, b) in enumerate(cores)]
ya, yb = bounds[cn - 1]
d = np.load(f'{P}/notes/fontkey/blobs.npz'); meta, cid = d['meta'], d['cid']
counts = np.bincount(cid)
sel = sorted([(m[1], i) for i, m in enumerate(meta) if m[0] == pg and ya <= m[2] + m[4] / 2 <= yb])
crop = cv2.cvtColor(im[ya - 10:yb + 10, :], cv2.COLOR_GRAY2BGR); crop = cv2.resize(crop, None, fx=2, fy=2)
band = np.full((60, crop.shape[1], 3), 255, np.uint8)
for j, (x, i) in enumerate(sel):
    n, bx, by, bw, bh = meta[i]
    cv2.rectangle(crop, (2 * bx, 2 * (by - ya + 10)), (2 * (bx + bw), 2 * (by - ya + 10 + bh)), (0, 0, 255) if j % 2 else (255, 0, 0), 1)
    cv2.putText(band, f'{cid[i]}', (2 * bx, 22 + 26 * (j % 2)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255) if j % 2 else (255, 0, 0), 1)
cv2.imwrite(out, np.vstack([band, crop]))
print(' '.join(f'C{cid[i]}(n{counts[cid[i]]})@{meta[i][1]}' for x, i in sel))
