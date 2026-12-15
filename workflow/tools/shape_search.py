# Font-key checker: show EVERY occurrence of one printed shape across the book, each in its word context,
# so a reading convention (e.g. "this hook = ହି") can be confirmed or refuted in one look.
# Query either by cluster id (from notes/fontkey/sheetNNN.png) or by a point on a page (the shape under it).
# usage: python3 -I tools/shape_search.py P_DIR --cluster C15 OUT.png [--max 40]
#        python3 -I tools/shape_search.py P_DIR --at PAGE X Y OUT.png [--max 40] [--near 0.18]
#   --at: page number (3–14) and pixel x,y in src/pages/p-NN.png; finds the blob there, then all blobs whose shape
#         is within --near (mean pixel distance) of it, nearest first.
import sys, numpy as np, cv2
P = sys.argv[1]; a = sys.argv[2:]
d = np.load(f'{P}/notes/fontkey/blobs.npz'); X, cid, meta = d['X'], d['cid'], d['meta']
mx = int(a[a.index('--max') + 1]) if '--max' in a else 40
near = float(a[a.index('--near') + 1]) if '--near' in a else 0.18
if a[0] == '--cluster':
    c = int(a[1].lstrip('C')); out = a[2]; idx = list(np.where(cid == c)[0]); title = f'cluster C{c}: {len(idx)} occurrences'
else:
    pg, x, y, out = int(a[1]), int(a[2]), int(a[3]), a[4]
    hit = [i for i, (n, bx, by, bw, bh) in enumerate(meta) if n == pg and bx <= x <= bx + bw and by <= y <= by + bh]
    if not hit: sys.exit('no shape at that point')
    q = hit[0]; dist = np.abs(X - X[q]).mean(1); idx = [int(i) for i in np.argsort(dist) if dist[i] < near]
    title = f'shapes like p{pg}({x},{y}): {len(idx)} within {near}'
pages = {}
rows = []
for i in idx[:mx]:
    n, x, y, w, h = meta[i]
    if n not in pages: pages[n] = cv2.cvtColor(cv2.imread(f'{P}/src/pages/p-{n:02d}.png', cv2.IMREAD_GRAYSCALE), cv2.COLOR_GRAY2BGR)
    pg = pages[n]; x0, x1 = max(0, x - 160), min(pg.shape[1], x + w + 160); y0, y1 = max(0, y - 30), min(pg.shape[0], y + h + 30)
    ctx = pg[y0:y1, x0:x1].copy(); cv2.rectangle(ctx, (x - x0 - 2, y - y0 - 2), (x - x0 + w + 2, y - y0 + h + 2), (0, 0, 255), 2)
    ctx = cv2.resize(ctx, (int(ctx.shape[1] * 64 / ctx.shape[0]), 64))
    ctx = cv2.copyMakeBorder(ctx, 0, 0, 0, max(0, 460 - ctx.shape[1]), cv2.BORDER_CONSTANT, value=(255, 255, 255))[:, :460]
    lab = np.full((64, 110, 3), 255, np.uint8); cv2.putText(lab, f'p{n} y{y}', (4, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)
    rows.append(np.hstack([lab, ctx]))
cols = [np.vstack(rows[k:k + 20]) for k in range(0, len(rows), 20)]
h = max(c.shape[0] for c in cols); cols = [cv2.copyMakeBorder(c, 0, h - c.shape[0], 0, 8, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for c in cols]
img = np.hstack(cols); head = np.full((34, img.shape[1], 3), 255, np.uint8)
cv2.putText(head, title, (6, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 0, 0), 2)
cv2.imwrite(out, np.vstack([head, img])); print(title, '->', out)
