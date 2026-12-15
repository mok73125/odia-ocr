# Build the training set: one pair per printed line image, text from the most trusted source:
# agent-settled HIGH (corrections applied) > older clean pairs; drops any crop that is gold, shared by 2 reader lines,
# or settled with medium/low confidence (its old text is then not trustworthy either).
# usage: python3 -I tools/build_pairs.py P_DIR OUT.tsv   (env MINCONF=medium also takes medium-confidence settled lines)
import sys, os, collections
P, OUT = sys.argv[1], sys.argv[2]
lm = {}; crops = collections.Counter()
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); lm[(pg, la)] = cr; crops[cr] += 1
gold = {lm[tuple(l.split('\t')[:2])] for l in open(f'{P}/gold/final.tsv', encoding='utf-8') if tuple(l.split('\t')[:2]) in lm}
st = {}
for l in open(f'{P}/witness/J/settled.tsv', encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if (c[0], c[1]) in lm: st[lm[(c[0], c[1])]] = (c[3], c[2])
pairs, why = {}, collections.Counter()
OKC = {'high'} | ({'medium'} if os.environ.get('MINCONF') == 'medium' else set())
for cr, (conf, t) in st.items():
    if conf in OKC: pairs[cr] = t
for l in open(f'{P}/train/clean25_pairs.tsv', encoding='utf-8'):
    i, img, t = l.rstrip('\n').split('\t'); cr = os.path.basename(img)[:-4]
    if cr in st and st[cr][0] not in OKC: why['old pair dropped: settled says ' + st[cr][0]] += 1; continue
    pairs.setdefault(cr, t)
dev = {lm[tuple(l.split('\t')[:2])] for l in open(f'{P}/gold/dev.tsv', encoding='utf-8') if tuple(l.split('\t')[:2]) in lm} if os.path.exists(f'{P}/gold/dev.tsv') and not os.environ.get('NODEV') else set()
for cr in list(pairs):
    if cr in gold: del pairs[cr]; why['gold'] += 1
    elif cr in dev: del pairs[cr]; why['dev (held out for choosing settings)'] += 1
    elif crops[cr] > 1: del pairs[cr]; why['shared crop'] += 1
open(OUT, 'w', encoding='utf-8').writelines(f'tr_{cr.replace("-", "_")}\tlines_v2/{cr}.png\t{t}\n' for cr, t in sorted(pairs.items()))
print(f'{len(pairs)} training lines; dropped: {dict(why)}')
