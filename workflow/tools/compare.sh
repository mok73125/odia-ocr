#!/bin/bash
# Compare two training sets (or settings) fairly: 3 seeds each, two runs at a time (1 thread each), then mean and
# range per option on the tuning lines (dev) and the test lines (gold). Tonight a single run moved by ~2 points with
# only the random distortions changed, so one run per option cannot settle a difference smaller than that.
# usage: [LR_A=..] [LR_B=..] [IT_A=..] [IT_B=..] bash tools/compare.sh NAME_A PAIRS_A NAME_B PAIRS_B [ITERS=800]
cd "$(dirname "$0")/.."; A=$1; PA=$2; B=$3; PB=$4; IT=${5:-800}
# resumable (2026-10-27, after a workspace restart killed a run): a run already recorded in experiments.tsv is skipped
done_() { grep -q "^$1	" train/experiments.tsv 2>/dev/null; }
for s in 1 2 3; do
  done_ ${A}_s$s || bash tools/exp.sh ${A}_s$s $PA ${IT_A:-$IT} $s 1 ${LR_A:-0.002} &
  done_ ${B}_s$s || bash tools/exp.sh ${B}_s$s $PB ${IT_B:-$IT} $s 1 ${LR_B:-0.002} &
  wait
done
python3 - "$A" "$B" <<'PY'
import sys, statistics as st
rows = [l.rstrip('\n').split('\t') for l in open('train/experiments.tsv', encoding='utf-8')][1:]
for name in sys.argv[1:]:
    r = [x for x in rows if x[0].rsplit('_s', 1)[0] == name]
    d = [float(x[8]) for x in r if x[8]]; g = [float(x[10]) for x in r if x[10]]
    if d: print(f'{name}: dev CER mean {st.mean(d):.1f} (range {min(d)}–{max(d)}); test CER mean {st.mean(g):.1f} (range {min(g)}–{max(g)}); runs {len(r)}')
PY
