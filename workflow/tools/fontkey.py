# Book-specific OCR, stage 1: build shape clusters and labelling sheets.
# Saves notes/fontkey/blobs.npz (features, positions, cluster ids) and sheets sheetNN.png:
# each row = cluster id + count + 5 sample shapes + one context strip (the shape outlined in red within its line).
# usage: python3 -I tools/fontkey.py P_DIR [thr]
import sys, os, numpy as np, cv2, json
P = sys.argv[1]; THR = float(sys.argv[2]) if len(sys.argv) > 2 else 0.15
import glob as _g, re as _re
def _pages(P): return sorted(int(_re.search(r'p-(\d+)\.png', f).group(1)) for f in _g.glob(f'{P}/src/pages/p-*.png'))  # every page image present
OUT = f'{P}/notes/fontkey'; os.makedirs(OUT, exist_ok=True)
pages, blobs = {}, []
for n in _pages(P):
    im = cv2.imread(f'{P}/src/pages/p-{n:02d}.png', cv2.IMREAD_GRAYSCALE)
    pages[n] = im; h, w = im.shape
    bw = (im < 140).astype(np.uint8); bw[int(h * 0.955):, :] = 0
    k, lab, st, _ = cv2.connectedComponentsWithStats(bw, 8)
    for i in range(1, k):
        x, y, ww, hh, a = st[i]
        if a < 25: continue
        blobs.append((n, int(x), int(y), int(ww), int(hh), (lab[y:y+hh, x:x+ww] == i).astype(np.uint8) * 255))
S = 32
def feat(img):
    hh, ww = img.shape; m = max(hh, ww)
    pad = np.zeros((m, m), np.uint8); pad[(m-hh)//2:(m-hh)//2+hh, (m-ww)//2:(m-ww)//2+ww] = img
    v = cv2.resize(pad, (S, S), interpolation=cv2.INTER_AREA).astype(np.float32).ravel() / 255.0
    return np.concatenate([v, [hh / 60.0, ww / 60.0]])
X = np.stack([feat(b[5]) for b in blobs])
order = np.argsort(-X[:, :S*S].sum(1)); leaders = []; cid = np.full(len(blobs), -1)
for idx in order:
    if leaders:
        d = np.abs(X[leaders] - X[idx]).mean(1); j = int(np.argmin(d))
        if d[j] < THR: cid[idx] = j; continue
    leaders.append(int(idx)); cid[idx] = len(leaders) - 1
counts = np.bincount(cid)
rank = np.argsort(-counts)                     # cluster ids by size
newid = np.empty_like(rank); newid[rank] = np.arange(len(rank))
cid = newid[cid]; counts = counts[rank]
meta = np.array([b[:5] for b in blobs], dtype=np.int32)
np.savez_compressed(f'{OUT}/blobs.npz', X=X, cid=cid, meta=meta, thr=THR)
cum = np.cumsum(counts) / counts.sum()
print(f'thr {THR}: {len(counts)} clusters; 80% by {int(np.searchsorted(cum,.8))+1}, 90% by {int(np.searchsorted(cum,.9))+1}, 95% by {int(np.searchsorted(cum,.95))+1}')
# sheets
def cell(img, s=56):
    img = cv2.copyMakeBorder(img, 3, 3, 3, 3, cv2.BORDER_CONSTANT, value=0); hh, ww = img.shape; m = max(hh, ww)
    pad = np.zeros((m, m), np.uint8); pad[(m-hh)//2:(m-hh)//2+hh, (m-ww)//2:(m-ww)//2+ww] = img
    return 255 - cv2.resize(pad, (s, s), interpolation=cv2.INTER_NEAREST)
ROWS = 16; ncl = len(counts)
for sh in range(0, ncl, ROWS):
    rows = []
    for c in range(sh, min(sh + ROWS, ncl)):
        mem = np.where(cid == c)[0]
        pick = mem[np.linspace(0, len(mem) - 1, min(5, len(mem))).astype(int)]
        imgs = [cell(blobs[i][5]) for i in pick] + [np.full((56, 56), 255, np.uint8)] * (5 - len(pick))
        n, x, y, ww, hh, _ = blobs[mem[0]]
        pg = cv2.cvtColor(pages[n], cv2.COLOR_GRAY2BGR)
        x0, x1 = max(0, x - 140), min(pg.shape[1], x + ww + 140); y0, y1 = max(0, y - 25), min(pg.shape[0], y + hh + 25)
        ctx = pg[y0:y1, x0:x1].copy(); cv2.rectangle(ctx, (x - x0 - 2, y - y0 - 2), (x - x0 + ww + 2, y - y0 + hh + 2), (0, 0, 255), 2)
        ctx = cv2.resize(ctx, (int(ctx.shape[1] * 56 / ctx.shape[0]), 56))
        ctx = cv2.copyMakeBorder(ctx, 0, 0, 0, max(0, 360 - ctx.shape[1]), cv2.BORDER_CONSTANT, value=(255, 255, 255))[:, :360]
        lab = np.full((56, 130, 3), 255, np.uint8)
        cv2.putText(lab, f'C{c}', (4, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 0, 0), 2)
        cv2.putText(lab, f'n={counts[c]}', (4, 48), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)
        row = np.hstack([lab] + [cv2.cvtColor(i, cv2.COLOR_GRAY2BGR) for i in imgs] + [np.full((56, 8, 3), 160, np.uint8), ctx])
        rows.append(cv2.copyMakeBorder(row, 2, 2, 0, 0, cv2.BORDER_CONSTANT, value=(160, 160, 160)))
    cv2.imwrite(f'{OUT}/sheet{sh // ROWS:03d}.png', np.vstack(rows))
print('sheets', (ncl + ROWS - 1) // ROWS)
