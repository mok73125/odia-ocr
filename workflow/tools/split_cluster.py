# Split a mixed shape cluster into k sub-groups (k-means, farthest-point init) and list members as "pPG yY".
# usage: python3 -I tools/split_cluster.py P_DIR Cn K [--apply]   (--apply writes new cluster ids for all but the largest group)
import sys, numpy as np
P, c, K = sys.argv[1], int(sys.argv[2].lstrip('C')), int(sys.argv[3])
d = dict(np.load(f'{P}/notes/fontkey/blobs.npz')); X, cid, meta = d['X'], d['cid'].copy(), d['meta']
idx = np.where(cid == c)[0]; F = X[idx].astype(float)
cent = [F[0]]
for _ in range(K - 1): cent.append(F[((F[:, None] - np.array(cent)[None]) ** 2).sum(-1).min(1).argmax()])
C = np.array(cent)
for _ in range(50):
    lab = ((F[:, None] - C[None]) ** 2).sum(-1).argmin(1); C = np.array([F[lab == k].mean(0) if (lab == k).any() else C[k] for k in range(K)])
order = np.argsort([-(lab == k).sum() for k in range(K)])
nxt = int(cid.max()) + 1
for r, k in enumerate(order):
    mem = idx[lab == k]; tag = f'C{c}' if r == 0 else f'C{nxt + r - 1}'
    print(tag, len(mem), ' '.join(f'p{meta[i][0]} y{meta[i][2]}' for i in mem))
    if '--apply' in sys.argv and r > 0: cid[mem] = nxt + r - 1
if '--apply' in sys.argv: d['cid'] = cid; np.savez(f'{P}/notes/fontkey/blobs.npz', **d); print('applied')
