# Data augmentation for line training pairs: makes K variants of each line image (same text) that mimic
# letterpress variation: thinner/thicker ink (erode/dilate), slight rotation, small vertical shift, speckle noise.
# usage: python3 -I tools/augment.py IN_PAIRS.tsv OUT_DIR OUT_PAIRS.tsv [K=3]
import sys, os, random, numpy as np, cv2
src, out, outpairs = sys.argv[1], sys.argv[2], sys.argv[3]; K = int(sys.argv[4]) if len(sys.argv) > 4 else 3
os.makedirs(out, exist_ok=True); random.seed(int(os.environ.get('AUG_SEED', '1'))); rows = []
for r in open(src, encoding='utf-8'):
    if not r.strip(): continue
    lid, img, gt = r.rstrip('\n').split('\t')[:3]
    rows.append(r.rstrip('\n'))
    im = cv2.imread(img, cv2.IMREAD_GRAYSCALE)
    for k in range(K):
        a = im.copy()
        op = k % 3
        ker = np.ones((2, 2), np.uint8)
        if op == 0: a = cv2.dilate(a, ker)          # white grows -> thinner ink
        elif op == 1: a = cv2.erode(a, ker)         # black grows -> thicker ink
        ang = random.uniform(-0.6, 0.6); h, w = a.shape
        M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0); M[1, 2] += random.uniform(-2, 2)
        a = cv2.warpAffine(a, M, (w, h), borderValue=255)
        if op == 2:
            noise = np.random.RandomState(k).rand(h, w) < 0.002; a[noise] = 0
        p = f'{out}/{lid}_aug{k}.png'; cv2.imwrite(p, a)
        rows.append(f'{lid}_aug{k}\t{p}\t{gt}')
open(outpairs, 'w', encoding='utf-8').write('\n'.join(rows) + '\n'); print(len(rows), 'pairs')
