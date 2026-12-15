# Make a small SYNTHETIC project folder (no book content) so the pipeline stages can be run and tested.
# Pages are rendered from random Odia syllables with a system font; the text means nothing. Only the folder layout matters.
# usage: python3 -I make_example_project.py OUT_DIR [FONT.ttf]
import sys, os, random
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; FONT = sys.argv[2] if len(sys.argv) > 2 else '/usr/share/fonts/truetype/freefont/FreeSerif.ttf'
random.seed(7)
cons = list('କଖଗଘଙଚଛଜଝଞଟଠଡଢଣତଥଦଧନପଫବଭମଯରଲଳଶଷସହ')
vows = ['', 'ା', 'ି', 'ୀ', 'ୁ', 'ୂ', 'େ', 'ୈ', 'ୋ', 'ୌ']
def word(): return ''.join(random.choice(cons) + random.choice(vows) for _ in range(random.randint(2, 4)))
def line(): return ' '.join(word() for _ in range(random.randint(3, 5)))
NP, NL = 8, 14
os.makedirs(f'{OUT}/src/pages', exist_ok=True); os.makedirs(f'{OUT}/witness/J', exist_ok=True)
f = ImageFont.truetype(FONT, 44); W, H = 1500, 2100
rows = []
for p in range(1, NP + 1):
    im = Image.new('L', (W, H), 255); d = ImageDraw.Draw(im)
    y = int(H * 0.08)
    for l in range(1, NL + 1):
        t = line(); d.text((120, y), t, font=f, fill=20); rows.append((f'{p:02d}', f'L{l:02d}', t)); y += 118
    im.save(f'{OUT}/src/pages/p-{p:02d}.png')
with open(f'{OUT}/text_truth.tsv', 'w', encoding='utf-8') as o:
    for r in rows: o.write('\t'.join(r) + '\n')
# Layout files the tools read. The text is the truth by construction, so every line counts as 'high' confidence;
# pages 1-4 train, pages 5-8 are the held-out gold set (56 lines, above the leak guard's 48-crop minimum).
for d in ('notes/fontkey', 'gold/set1', 'train', 'judge/out', 'witness/A', 'witness/B'): os.makedirs(f'{OUT}/{d}', exist_ok=True)
with open(f'{OUT}/notes/linemap.tsv', 'w', encoding='utf-8') as lm, open(f'{OUT}/witness/J/settled.tsv', 'w', encoding='utf-8') as st, \
     open(f'{OUT}/gold/final.tsv', 'w', encoding='utf-8') as g1, open(f'{OUT}/gold/final_agreed.tsv', 'w', encoding='utf-8') as g2, \
     open(f'{OUT}/gold/set1/gold.tsv', 'w', encoding='utf-8') as g3, open(f'{OUT}/gold/dev.tsv', 'w') as dv, open(f'{OUT}/train/clean25_pairs.tsv', 'w') as cp:
    lm.write('page\tlineA\tcrop\tsim\n')
    for pg, la, t in rows:
        lm.write(f'{pg}\t{la}\tp{pg}-{la}\t1.0\n'); st.write(f'{pg}\t{la}\t{t}\thigh\n')
        if int(pg) >= 5:
            g1.write(f'{pg}\t{la}\t{t}\ttest\n'); g2.write(f'{pg}\t{la}\t{t}\n'); g3.write(f'{pg}\t{la}\t{t}\tcrop p{pg}-{la}\n')
open(f'{OUT}/judge/corrections.tsv', 'w').close(); open(f'{OUT}/notes/fontkey/rules.tsv', 'w').close()  # empty: no corrections, no font-key rules yet
pg_rows = {}
for pg, la, t in rows: pg_rows.setdefault(pg, []).append(f'{la} {t}')
for pg, ls in pg_rows.items():   # both 'readers' hold the true text, so every line is agreed
    for w in ('A', 'B'): open(f'{OUT}/witness/{w}/p{pg}.txt', 'w', encoding='utf-8').write('\n'.join(ls) + '\n')
print(len(rows), 'lines on', NP, 'pages ->', OUT)
