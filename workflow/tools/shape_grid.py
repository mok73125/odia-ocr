# (merged from a shape agent's helper) usage: python3 -I tools/shape_grid.py P_DIR Cn OUT.png [CONTEXT_PX=30] -> OUT_0.png, OUT_1.png ...
# grid of every occurrence of a cluster: glyph crop + small context, sorted by distance to medoid (outliers at end)
import sys, numpy as np, cv2
P, c, out = sys.argv[1], int(sys.argv[2].lstrip('C')), sys.argv[3]
ctxw = int(sys.argv[4]) if len(sys.argv) > 4 else 30
d = np.load(f'{P}/notes/fontkey/blobs.npz'); X, cid, meta = d['X'], d['cid'], d['meta']
idx = np.where(cid == c)[0]; med = np.median(X[idx], 0); dist = np.abs(X[idx] - med).mean(1)
order = idx[np.argsort(dist)]; ds = np.sort(dist)
pages = {}; tiles = []
for k, i in enumerate(order):
    n, x, y, w, h = meta[i]
    if n not in pages: pages[n] = cv2.cvtColor(cv2.imread(f'{P}/src/pages/p-{n:02d}.png', 0), cv2.COLOR_GRAY2BGR)
    pg = pages[n]; x0, x1 = max(0, x - ctxw), min(pg.shape[1], x + w + ctxw); y0, y1 = max(0, y - 12), min(pg.shape[0], y + h + 12)
    t = pg[y0:y1, x0:x1].copy(); cv2.rectangle(t, (x-x0-1, y-y0-1), (x-x0+w+1, y-y0+h+1), (0,0,255), 1)
    t = cv2.resize(t, (int(t.shape[1]*70/t.shape[0]), 70))
    T = np.full((88, 60+2*ctxw*70//60 + 40, 3), 255, np.uint8)
    T = np.full((88, max(t.shape[1], 120)+4, 3), 255, np.uint8); T[:70, :t.shape[1]] = t
    cv2.putText(T, f'{k}:p{n}y{y} {ds[k]:.2f}', (1, 84), cv2.FONT_HERSHEY_SIMPLEX, 0.33, (200,0,0), 1)
    tiles.append(T)
W = max(t.shape[1] for t in tiles); tiles = [cv2.copyMakeBorder(t, 0, 0, 0, W-t.shape[1], cv2.BORDER_CONSTANT, value=(255,255,255)) for t in tiles]
cols = 8
while len(tiles) % cols: tiles.append(np.full_like(tiles[0], 255))
rows = [np.hstack(tiles[r:r+cols]) for r in range(0, len(tiles), cols)]
# split into chunks of 10 rows
for j in range(0, len(rows), 10):
    cv2.imwrite(out.replace('.png', f'_{j//10}.png'), np.vstack(rows[j:j+10]))
print(len(order))
