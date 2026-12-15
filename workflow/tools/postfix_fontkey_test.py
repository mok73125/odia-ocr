# Test: does font-key post-correction (tools/propose_fixes.py, top proposal per flagged word) lower a model's CER on
# the gold lines?  Prints CER before/after and every change, so wins and losses can be checked by eye.
# usage: python3 -I tools/postfix_fontkey_test.py P_DIR MODEL.traineddata
import sys, os, re, subprocess, collections, unicodedata, tempfile
P, MODEL = sys.argv[1], sys.argv[2]; sys.path.insert(0, f'{P}/tools'); from ocr_cache import ocr_line
nfc = lambda s: unicodedata.normalize('NFC', ' '.join(s.split()))
def lev(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]
lm, n = {}, collections.Counter()
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); lm[(pg, la)] = cr; n[cr] += 1
rows, gold = [], {}
for l in open(f'{P}/' + os.environ.get('LINES','gold/final.tsv') + '', encoding='utf-8'):
    c = l.rstrip('\n').split('\t'); k = (c[0], c[1])
    if k not in lm or n[lm[k]] > 1: continue
    t = nfc(ocr_line(f'{P}/lines_v2/{lm[k]}.png', MODEL, f'{P}/train/ocr_cache').replace('||', '॥').replace('|', '।'))
    gold[k] = nfc(c[2]); rows.append((c[0], c[1], t))
with tempfile.NamedTemporaryFile('w', suffix='.tsv', delete=False, encoding='utf-8') as f:
    f.writelines('\t'.join(r) + '\n' for r in rows); fn = f.name
out = subprocess.run(['python3', '-I', f'{P}/tools/propose_fixes.py', P, fn], capture_output=True, text=True).stdout
fixed = {(r[0], r[1]): r[2] for r in rows}
for l in out.splitlines():
    m = re.match(r'p(\d\d) (L\d+): "([^"]*)" \(missing printed "[^"]*"\) -> (.*)', l)
    if not m or 'no single edit' in m.group(4): continue
    k = (m.group(1), m.group(2)); fixed[k] = fixed[k].replace(m.group(3), m.group(4).split(' | ')[0], 1)
E0 = sum(lev(r[2], gold[(r[0], r[1])]) for r in rows); E1 = sum(lev(fixed[(r[0], r[1])], gold[(r[0], r[1])]) for r in rows)
N = sum(len(g) for g in gold.values())
print(f'{len(rows)} lines; CER before {100*E0/N:.1f}%  after {100*E1/N:.1f}%')
for r in rows:
    k = (r[0], r[1])
    if fixed[k] != r[2]:
        a, b = lev(r[2], gold[k]), lev(fixed[k], gold[k]); print(f'  p{k[0]} {k[1]}: edits to gold {a} -> {b}', 'BETTER' if b < a else 'WORSE' if b > a else 'same')
