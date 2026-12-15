# Merge the two independent gold readings (set P = gold/X, X2, X3; set Q = gold/Y, Y2, Y3).
# Lines where P and Q agree exactly -> gold/final.tsv (status=agreed).
# Lines where they differ -> gold/disputes.md with a character-level diff and a side-by-side image
# (the line crop, plus a 3x zoom of the region where the difference falls) for fast adjudication by eye.
# usage: python3 -I tools/gold_merge.py P_DIR
import sys, os, glob, json, difflib, unicodedata, re
from PIL import Image, ImageOps
P = sys.argv[1]
nfc = lambda s: unicodedata.normalize('NFC', ' '.join(s.split()))
sel = json.load(open(f'{P}/notes/gold_selection.json'))
linemap = {}
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); linemap[(pg, la)] = cr
def readset(prefix):
    out = {}
    for f in glob.glob(f'{P}/gold/{prefix}*/gold.tsv'):
        for row in open(f, encoding='utf-8'):
            c = row.rstrip('\n').split('\t')
            if len(c) >= 3 and re.match(r'^\d+$', c[0].strip()):
                out[(c[0].strip().zfill(2), c[1].strip())] = (nfc(c[2]), c[3] if len(c) > 3 else '', c[4] if len(c) > 4 else '', os.path.basename(os.path.dirname(f)))
    return out
Pp, Qq = readset('X'), readset('Y')
os.makedirs(f'{P}/gold/disputes', exist_ok=True)
final, md, agreed, disputed, missing = [], ['# Gold disputes (P = X-set, Q = Y-set)\n'], 0, 0, 0
for s in sel:
    key = (s['page'], s['lineA'])
    if key not in Pp or key not in Qq: missing += 1; continue
    a, b = Pp[key][0], Qq[key][0]
    if a == b:
        agreed += 1; final.append(f'{key[0]}\t{key[1]}\t{a}\tagreed'); continue
    disputed += 1
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    diffs = [f'`{a[i1:i2] or "∅"}` vs `{b[j1:j2] or "∅"}` (P pos {i1})' for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
    crop = linemap.get(key)
    img_note = ''
    if crop and os.path.exists(f'{P}/lines_v2/{crop}.png'):
        im = Image.open(f'{P}/lines_v2/{crop}.png').convert('L')
        out = f'{P}/gold/disputes/{key[0]}_{key[1]}.png'
        # zoom on the region proportional to the first difference position
        first = next((i1 for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal'), 0)
        frac = first / max(1, len(a)); w = im.width
        x0 = max(0, int(w * (frac - 0.15))); x1 = min(w, int(w * (frac + 0.2)))
        z = ImageOps.autocontrast(im.crop((x0, 0, x1, im.height))); z = z.resize((z.width * 2, z.height * 2))
        canvas = Image.new('L', (max(w, z.width), im.height + z.height + 10), 255)
        canvas.paste(im, (0, 0)); canvas.paste(z, (0, im.height + 10)); canvas.save(out)
        img_note = f'\n  - image: gold/disputes/{key[0]}_{key[1]}.png (line, then 2x zoom near first difference)'
    md.append(f'## p{key[0]} {key[1]} (crop {crop})\n- P ({Pp[key][3]}, {Pp[key][1]}): {a}\n- Q ({Qq[key][3]}, {Qq[key][1]}): {b}\n- diffs: ' + '; '.join(diffs) +
              f'\n- P notes: {Pp[key][2][:300]}\n- Q notes: {Qq[key][2][:300]}{img_note}\n- ruling: \n')
open(f'{P}/gold/final_agreed.tsv', 'w', encoding='utf-8').write('\n'.join(final) + '\n')
open(f'{P}/gold/disputes.md', 'w', encoding='utf-8').write('\n'.join(md))
print(f'agreed {agreed}, disputed {disputed}, not yet read by both {missing}')
