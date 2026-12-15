# Compare two cross-validation runs line by line: total CER of each, lines better/worse, two-sided sign test.
# Written 2026-10-27 (each comparison so far was a one-off snippet). Both runs must cover the same lines.
# usage: python3 -I tools/kfold_cmp.py P_DIR NAME_A NAME_B      (reads train/kfold_NAME.tsv)
import sys, math
P, A, B = sys.argv[1:4]
def load(n): return {c[0]: (int(c[2]), int(c[3])) for c in (l.rstrip('\n').split('\t') for l in open(f'{P}/train/kfold_{n}.tsv', encoding='utf-8'))}
a, b = load(A), load(B); common = sorted(set(a) & set(b))
if len(common) != len(a) or len(common) != len(b): print(f'WARNING: runs cover different lines ({len(a)} vs {len(b)}, {len(common)} shared)')
cer = lambda d: 100 * sum(d[k][0] for k in common) / sum(d[k][1] for k in common)
better = sum(b[k][0] < a[k][0] for k in common); worse = sum(b[k][0] > a[k][0] for k in common); n = better + worse
p = min(1.0, 2 * sum(math.comb(n, i) for i in range(0, min(better, worse) + 1)) / 2 ** n) if n else 1.0
print(f'{A}: {cer(a):.1f}%  {B}: {cer(b):.1f}%  on {len(common)} held-out lines')
print(f'{B} better on {better}, worse on {worse}, same on {len(common) - n}; two-sided sign p={p:.4f}')
