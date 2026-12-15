# Plan the next judging round from what is settled: (1) second look for medium/low lines, (2) quick spot check of
# AGREED-CLEAN lines nobody judged, (3) anything still unjudged. Writes judge/next_batches.txt, ~N lines per agent.
# usage: python3 -I tools/next_batches.py P_DIR [N=21]
import sys
P = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 21
gold = {tuple(l.split('\t')[:2]) for l in open(f'{P}/gold/final.tsv', encoding='utf-8')}
st = {}
try:
    for l in open(f'{P}/witness/J/settled.tsv', encoding='utf-8'):
        c = l.rstrip('\n').split('\t'); st[(c[0], c[1])] = c[3]
except FileNotFoundError: pass
idx = [l.rstrip('\n').split('\t') for l in open(f'{P}/packets/INDEX.tsv', encoding='utf-8')][1:]
second = [f'p{r[0]}-{r[1]}' for r in idx if st.get((r[0], r[1]), 'high') in ('medium', 'low', 'medium-high')]
clean = [f'p{r[0]}-{r[1]}' for r in idx if r[3] == 'AGREED-CLEAN' and (r[0], r[1]) not in gold and (r[0], r[1]) not in st]
unj = [f'p{r[0]}-{r[1]}' for r in idx if r[3] != 'AGREED-CLEAN' and (r[0], r[1]) not in gold and (r[0], r[1]) not in st]
out = []
for name, L in (('SECOND-LOOK', second), ('SPOT-CHECK', clean), ('UNJUDGED', unj)):
    for i in range(0, len(L), N): out.append(f'{name}\t' + ' '.join(L[i:i + N]))
open(f'{P}/judge/next_batches.txt', 'w').write('\n'.join(out) + '\n')
print(f'second look {len(second)}, spot check {len(clean)}, unjudged {len(unj)} -> {len(out)} batches')
