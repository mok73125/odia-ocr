# Trim a line crop to its own text band (v2: largest ink band, not darkest row) (2026-10-27: 21 of 200 crops were >240 px tall with pieces of neighbouring
# lines, rules or blank space; their error averaged 32% vs 11%). Finds the densest ink row, grows the band up and down
# while rows keep ink, and stops at the first blank gap of GAP rows, so marks above/below the letters (reph, i-sign,
# candrabindu, u-signs) that touch or nearly touch the line stay in; then adds a small margin. Width is kept.
# usage: python3 -I tools/trim_crop.py IN.png OUT.png [GAP=6] [PAD=6]      (or import trim(img))
import sys, numpy as np, cv2
def trim(im, gap=6, pad=6, min_h=20, min_out=100):   # min_out 100: a 34-px band (p14 L15) made a fold collapse, 2026-10-27
    # split rows into bands separated by >= gap blank rows; keep the band with the most ink among bands at least
    # min_h rows tall (a printed rule is one very dark but thin band: picking the darkest ROW chose rules, 2026-10-27)
    ink = (im < 128).sum(1); h = len(ink); thr = max(1, int(ink.max() * 0.01))
    bands, start, blank = [], None, 0
    for y in range(h):
        if ink[y] >= thr:
            if start is None: start = y
            blank = 0; last = y
        elif start is not None:
            blank += 1
            if blank >= gap: bands.append((start, last)); start = None
    if start is not None: bands.append((start, last))
    cand = [b for b in bands if b[1] - b[0] + 1 >= min_h] or bands
    if not cand: return im
    top, bot = max(cand, key=lambda b: ink[b[0]:b[1] + 1].sum())
    a, b = max(0, top - pad), min(h, bot + pad + 1)
    if min_out and b - a < min_out:   # never return a band thinner than min_out rows: grow it evenly within the image
        extra = min_out - (b - a); a = max(0, a - extra // 2); b = min(h, a + min_out); a = max(0, b - min_out)
    return im[a:b]
if __name__ == '__main__':
    a = sys.argv; im = cv2.imread(a[1], 0)
    out = trim(im, int(a[3]) if len(a) > 3 else 6, int(a[4]) if len(a) > 4 else 6)
    cv2.imwrite(a[2], out); print(im.shape, '->', out.shape)
