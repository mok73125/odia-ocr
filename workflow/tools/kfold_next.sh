#!/bin/bash
# K-fold cross-validation for decisions on small data (written 2026-10-27: dev has only 17 lines, so length and
# post-correction decisions kept coming out "probably"). Splits a pool of training pairs into K folds (stable, by
# line name), trains K models each without one fold, and scores every pool line once with a model that never saw it.
# The augmented copies of a line go with that line, so no held-out line leaks through its distorted copies.
# Resumable: a fold whose model exists is not retrained. Run it with the tracked background-task tool (not job.sh).
# usage: [K=5] [ITERS=1200] bash tools/kfold.sh NAME POOL_PAIRS.tsv     -> train/kfold_NAME.tsv + summary
# Gold lines must not be in the pool (build_pairs.py excludes them).
cd "$(dirname "$0")/.."; N=$1; POOL=$2; K=${K:-5}; IT=${ITERS:-1200}; TH=${THREADS:-2}
mkdir -p train/kfold_$N
python3 - "$POOL" "$K" "train/kfold_$N" <<'PY'
import sys, hashlib
pool, K, d = sys.argv[1], int(sys.argv[2]), sys.argv[3]
rows = [l.rstrip('\n') for l in open(pool, encoding='utf-8') if l.strip()]
fold = lambda name: int(hashlib.md5(name.encode()).hexdigest(), 16) % K
for k in range(K):
    with open(f'{d}/train{k}.tsv', 'w', encoding='utf-8') as tr, open(f'{d}/test{k}.tsv', 'w', encoding='utf-8') as te:
        for r in rows: (te if fold(r.split('\t')[0]) == k else tr).write(r + '\n')
PY
# folds run two at a time with 1 thread each: ~1.4x the throughput of one at 2 threads (measured 2026-10-27), and the
# thread count does not change the trained model (1 vs 2 threads gave byte-identical models, md5 bfedab17)
fold() { k=$1; th=${2:-1}; m=train/models/kf_${N}_$k.traineddata
  [ -f $m ] && { echo "fold $k: model exists, skipped"; return; }
  AUG_SEED=1 python3 -I tools/augment.py train/kfold_$N/train$k.tsv train/kf_${N}_${k}_img train/kfold_$N/aug$k.tsv 3 >/dev/null
  cat train/kfold_$N/train$k.tsv train/kfold_$N/aug$k.tsv > train/kfold_$N/all$k.tsv
  OMP_THREAD_LIMIT=$th LSTM_EXTRA="--learning_rate 0.002 --reset_learning_rate" python3 -I tools/pipeline.py . kf_${N}_$k train/kfold_$N/all$k.tsv $IT /nonexistent > train/kfold_$N/run$k.log 2>&1
  [ -f $m ] && [ "$KEEP_WORK" != 1 ] && rm -rf train/kf_${N}_$k train/kf_${N}_${k}_img   # free ~500 MB per fold (disk filled 2026-10-27)
  echo "fold $k trained"; }
# a fold left to train alone (odd K) gets both threads: thread count does not change the model (byte-identical, 2026-10-27)
k=0; while [ $k -lt $K ]; do
  if [ $((k+1)) -lt $K ]; then fold $k 1 & fold $((k+1)) 1 & wait; else fold $k 2; fi
  k=$((k+2)); done
python3 - "$N" "$K" <<'PY'
import sys, unicodedata
sys.path.insert(0, 'tools'); from ocr_cache import ocr_line
N, K = sys.argv[1], int(sys.argv[2]); nfc = lambda s: unicodedata.normalize('NFC', ' '.join(s.split()))
def lev(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]
E = C = 0; out = open(f'train/kfold_{N}.tsv', 'w', encoding='utf-8')
for k in range(K):
    for l in open(f'train/kfold_{N}/test{k}.tsv', encoding='utf-8'):
        name, img, ref = l.rstrip('\n').split('\t')[:3]; ref = nfc(ref)
        hyp = nfc(ocr_line(img, f'train/models/kf_{N}_{k}.traineddata', 'train/ocr_cache').replace('||', '॥').replace('|', '।'))
        e = lev(hyp, ref); E += e; C += len(ref); out.write(f'{name}\t{k}\t{e}\t{len(ref)}\t{hyp}\t{ref}\n')
print(f'{N}: {K}-fold CER {100 * E / C:.1f}% over {C} characters of held-out lines (per line: train/kfold_{N}.tsv)')
# broken-model guard (2026-10-27: one fold trained "normally" by its log yet read whole lines as one character)
import collections; fe, fc = collections.Counter(), collections.Counter()
for l in open(f'train/kfold_{N}.tsv', encoding='utf-8'):
    c = l.rstrip('\n').split('\t'); fe[c[1]] += int(c[2]); fc[c[1]] += int(c[3])
rates = {k: 100 * fe[k] / fc[k] for k in fc}; med = sorted(rates.values())[len(rates) // 2]
print('per fold: ' + ', '.join(f'{k} {v:.1f}%' for k, v in sorted(rates.items())))
for k, v in rates.items():
    if v > 2 * med and v > 30: print(f'WARNING: fold {k} at {v:.1f}% vs median {med:.1f}%: likely a broken model; do not trust the total')
PY
