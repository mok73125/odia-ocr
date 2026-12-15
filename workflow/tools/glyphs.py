# Feasibility test for a book-specific OCR: one typeface, letterpress -> identical sorts look (nearly) identical.
# 1) extract connected components (ink blobs) from the 1957 text pages
# 2) normalise each to a fixed-size bitmap and cluster near-identical shapes
# Reports: number of blobs, number of shape clusters, how many clusters cover 90/95/99% of blobs.
# usage: python3 -I tools/glyphs.py P_DIR [threshold]
import sys, glob, numpy as np, cv2, json, os
P = sys.argv[1]; THR = float(sys.argv[2]) if len(sys.argv) > 2 else 0.12
import glob as _g, re as _re
def _pages(P): return sorted(int(_re.search(r'p-(\d+)\.png', f).group(1)) for f in _g.glob(f'{P}/src/pages/p-*.png'))  # every page image present
blobs = []
for n in _pages(P):
    im = cv2.imread(f'{P}/src/pages/p-{n:02d}.png', cv2.IMREAD_GRAYSCALE)
    h, w = im.shape
    bw = (im < 140).astype(np.uint8)
    bw[int(h * 0.955):, :] = 0                     # drop digitiser footer
    k, lab, stats, _ = cv2.connectedComponentsWithStats(bw, 8)
    for i in range(1, k):
        x, y, ww, hh, area = stats[i]
        if area < 25: continue                      # specks
        crop = (lab[y:y + hh, x:x + ww] == i).astype(np.uint8) * 255
        blobs.append(dict(page=n, x=int(x), y=int(y), w=int(ww), h=int(hh), area=int(area), img=crop))
print('blobs', len(blobs))
S = 32
def feat(b):
    im = b['img']; hh, ww = im.shape; m = max(hh, ww)
    pad = np.zeros((m, m), np.uint8); pad[(m - hh) // 2:(m - hh) // 2 + hh, (m - ww) // 2:(m - ww) // 2 + ww] = im
    v = cv2.resize(pad, (S, S), interpolation=cv2.INTER_AREA).astype(np.float32).ravel() / 255.0
    return np.concatenate([v, [hh / 60.0, ww / 60.0]])   # keep absolute size: same shape at different size = different sort
X = np.stack([feat(b) for b in blobs])
# greedy leader clustering (order by frequency-ish: area)
order = np.argsort(-X[:, :S * S].sum(1))
leaders, members = [], []
for idx in order:
    v = X[idx]
    if leaders:
        L = X[leaders]
        d = np.abs(L - v).mean(1)
        j = int(np.argmin(d))
        if d[j] < THR:
            members[j].append(int(idx)); continue
    leaders.append(int(idx)); members.append([int(idx)])
sizes = sorted((len(m) for m in members), reverse=True)
tot = sum(sizes); cum = np.cumsum(sizes)
for q in (0.9, 0.95, 0.99, 1.0):
    print(f'clusters covering {int(q*100)}% of blobs:', int(np.searchsorted(cum, q * tot) + 1))
print('total clusters', len(sizes), '| singletons', sum(1 for s in sizes if s == 1))
json.dump({'thr': THR, 'n_blobs': len(blobs), 'n_clusters': len(sizes), 'sizes_top50': sizes[:50]},
          open(f'{P}/notes/glyph_feasibility.json', 'w'))
# contact sheet of the 60 biggest clusters (3 members each) for a visual check
big = sorted(range(len(members)), key=lambda j: -len(members[j]))[:60]
cells = []
for j in big:
    row = []
    for idx in members[j][:4]:
        im = blobs[idx]['img']; im = cv2.copyMakeBorder(im, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=0)
        im = cv2.resize(im, (48, 48), interpolation=cv2.INTER_NEAREST); row.append(255 - im)
    while len(row) < 4: row.append(np.full((48, 48), 255, np.uint8))
    cells.append(np.hstack(row + [np.full((48, 6), 128, np.uint8)]))
grid = [np.hstack(cells[i:i + 4]) for i in range(0, len(cells), 4)]
cv2.imwrite(f'{P}/notes/glyph_clusters_top60.png', np.vstack(grid))
