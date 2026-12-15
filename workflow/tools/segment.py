# Split page images into text-line crops, upscaled for reading.
# Line cores = runs where the smoothed ink profile is above 25% of the typical peak;
# cut points = the minimum of the profile between consecutive cores (vowel signs that
# touch neighbouring lines go to whichever side of the minimum they sit on; each crop is
# padded so marks near the cut stay visible in both crops).
# usage: python3 -I tools/segment.py PAGES_DIR OUT_DIR [--pattern=p-{}.png] [pages...]   (default 02-14)
#   1973 edition: --pattern=e{}.png 18 19 ... 35
# Writes OUT_DIR/pNN-LMM.png and OUT_DIR/pNN-index.png (page with numbered line boxes).
import sys, os
from PIL import Image, ImageDraw, ImageOps

src, out = sys.argv[1], sys.argv[2]
args = sys.argv[3:]
pat = 'p-{}.png'
if args and args[0].startswith('--pattern='):
    pat = args[0].split('=',1)[1]; args = args[1:]
import glob, re
_rx = re.compile('^' + re.escape(pat).replace(r'\{\}', r'(\d+)') + '$')
pages = args or sorted(m.group(1) for m in (_rx.match(os.path.basename(f)) for f in glob.glob(f'{src}/*')) if m)  # every page image present
os.makedirs(out, exist_ok=True)

for pg in pages:
    im = Image.open(f'{src}/' + pat.format(pg)).convert('L')
    w, h = im.size
    px = im.point(lambda v: 1 if v < 140 else 0).load()
    top, bot = int(h * 0.02), int(h * 0.955)   # skip frame edge and digitiser footer
    x0, x1 = int(w * 0.06), int(w * 0.94)
    raw = [sum(px[x, y] for x in range(x0, x1, 2)) if top <= y < bot else 0 for y in range(h)]
    k = 5
    sm = [sum(raw[max(0, y - k):y + k + 1]) / (2 * k + 1) for y in range(h)]
    peaks = sorted(v for v in sm if v > 0)
    ref = peaks[int(len(peaks) * 0.9)] if peaks else 1
    thr = ref * 0.25   # measured 01:46: 0.35 merged short headings (p03 15/16, p04 25/26 lines); 0.25 got 16/16, 26/26
    cores, inb = [], False
    for y, v in enumerate(sm):
        if v > thr and not inb: inb, s = True, y
        elif v <= thr and inb:
            inb = False
            if y - s >= 10: cores.append((s, y))
    cuts = []
    for (a1, b1), (a2, b2) in zip(cores, cores[1:]):
        seg = range(b1, a2 + 1)
        cuts.append(min(seg, key=lambda y: sm[y]))
    bounds = []
    for i, (a, b) in enumerate(cores):
        start = cuts[i - 1] if i > 0 else max(top, a - 30)
        end = cuts[i] if i < len(cuts) else min(bot, b + 30)
        bounds.append((start, end))
    idx = im.convert('RGB'); d = ImageDraw.Draw(idx)
    for i, (a, b) in enumerate(bounds, 1):
        pad = 14
        crop = im.crop((0, max(0, a - pad), w, min(h, b + pad)))
        crop = ImageOps.autocontrast(crop).resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
        crop.save(f'{out}/p{pg}-L{i:02d}.png')
        d.rectangle((3, a, w - 3, b), outline=(255, 0, 0), width=2)
        d.text((8, a + 2), f'L{i:02d}', fill=(255, 0, 0))
    idx.save(f'{out}/p{pg}-index.png')
    print(pg, len(bounds), 'lines')
