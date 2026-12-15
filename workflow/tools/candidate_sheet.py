# Review many rule candidates in one look: one row per cluster (proposed reading, count, then up to N occurrences with
# context, sorted nearest-to-centre first, plus the 4 farthest at the right end where outliers show), ROWS rows per image.
# Input = rule_candidates.py output (TSV: reading, cluster, share, examples, ...). Written 2026-10-27 (8 sheets per look
# instead of 1). A clean row still needs the full shape_grid sheet when the cluster has more occurrences than shown.
# usage: python3 -I tools/rule_candidates.py P ALL > C.tsv; python3 -I tools/candidate_sheet.py P C.tsv OUT_PREFIX [N=12] [ROWS=8]
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
P, IN, OUT = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 12; ROWS = int(sys.argv[5]) if len(sys.argv) > 5 else 8
d = np.load(f'{P}/notes/fontkey/blobs.npz'); X, cid, meta = d['X'].astype(float), d['cid'], d['meta']
pages = {}
def pg(n):
    if n not in pages: pages[n] = cv2.imread(f'{P}/src/pages/p-{n:02d}.png', 0)
    return pages[n]
font = None
for f in ['/usr/share/fonts/truetype/freefont/FreeSansBold.ttf', '/usr/share/fonts/truetype/noto/NotoSansOriya-Regular.ttf', '/usr/share/fonts/truetype/lohit-oriya/Lohit-Odia.ttf']:
    try: font = ImageFont.truetype(f, 26); break
    except Exception: pass
font = font or ImageFont.load_default()
seen, rows = set(), []
for l in open(IN, encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if len(c) < 3 or c[1] in seen: continue
    seen.add(c[1]); rows.append((c[0], c[1], c[2]))
TH, TW, LW = 70, 90, 170
for b in range(0, len(rows), ROWS):
    canvas = Image.new('L', (LW + (N + 5) * TW + 20, ROWS * (TH + 8)), 255); dr = ImageDraw.Draw(canvas)
    for r, (L, cl, share) in enumerate(rows[b:b + ROWS]):
        k = int(cl.lstrip('C')); idx = np.where(cid == k)[0]
        dist = np.abs(X[idx] - X[idx].mean(0)).mean(1); order = idx[np.argsort(dist)]
        pick = list(order[:N]) if len(order) <= N + 4 else list(order[:N]) + ([None] + list(order[-4:]) if len(order) > N + 4 else [])
        y0 = r * (TH + 8); dr.text((4, y0 + 4), f'{cl} {L}', font=font, fill=0)
        dr.text((4, y0 + 40), f'{len(idx)}x  {share}', fill=0)
        for j, i in enumerate(pick):
            if i is None: continue
            n, x, y, w, h = meta[i]; im = pg(n)
            cy, cx = y + h // 2, x + w // 2
            crop = im[max(cy - 30, 0):cy + 30, max(cx - 38, 0):cx + 38]
            crop = cv2.cvtColor(crop, cv2.COLOR_GRAY2BGR); ox, oy = cx - max(cx - 38, 0), cy - max(cy - 30, 0)
            cv2.rectangle(crop, (ox - w // 2 - 1, oy - h // 2 - 1), (ox + w // 2 + 1, oy + h // 2 + 1), (0, 0, 0), 1)
            t = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)).resize((TW - 6, TH - 6))
            canvas.paste(t, (LW + j * TW, y0 + 3))
    canvas.save(f'{OUT}_{b // ROWS}.png')
print(f'{len(rows)} clusters in {(len(rows) + ROWS - 1) // ROWS} sheet(s): {OUT}_0.png ...')
