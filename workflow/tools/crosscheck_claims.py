# Find sources cited by more than one translation section (same Praharaj leaf, same Miśra 1973 page+footnote,
# same 1926 couplet) and print each section's sentence about it side by side, so differing readings show up.
# usage: python3 -I tools/crosscheck_claims.py P_DIR [glob, default translation/t?_fixed.md]
import sys, re, glob, collections
P = sys.argv[1]; pat = sys.argv[2] if len(sys.argv) > 2 else 'translation/t?_fixed.md'
KEYS = [(r'(?:Pr|Praharaj)\.?\s*(?:vol\.?\s*|v)(\d)[,\s]*(?:leaf\s*|/)(\d+)', 'Praharaj v{} leaf {}'), (r'\bv(\d)/(\d{3,4})\b', 'Praharaj v{} leaf {}'), (r'(?:Miśra 1973|1973)[^.\n]{0,40}?fn\. ?(\d+)', 'Miśra 1973 fn. {}'),
        (r'couplet (\d+)', '1926 couplet {}')]
hits = collections.defaultdict(lambda: collections.defaultdict(list))
for f in sorted(glob.glob(f'{P}/{pat}')):
    name = re.search(r't\d', f.split('/')[-1]).group(0)
    for sent in re.split(r'(?<=[.;])\s+|\n', open(f, encoding='utf-8').read()):
        for rx, lab in KEYS:
            for m in re.finditer(rx, sent):
                if lab.startswith('1926') and '1926' not in sent: continue
                hits[lab.format(*m.groups())][name].append(sent.strip()[:220])
n = 0
for key, by in sorted(hits.items()):
    if len(by) < 2: continue
    n += 1; print(f'== {key}  (cited in {", ".join(sorted(by))})')
    for name, ss in sorted(by.items()):
        for s in dict.fromkeys(ss): print(f'  {name}: {s}')
print(f'{n} sources cited in more than one section')
