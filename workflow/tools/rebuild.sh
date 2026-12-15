#!/bin/bash
# One command after any change to rules, shape groups, readings or the model:
# settle doubts -> check the test set -> rebuild packets -> score.  usage: bash tools/rebuild.sh [MODEL]
set -e; cd "$(dirname "$0")/.."; M=${1:-train/models/aug25.traineddata}
for w in A B; do python3 -I tools/auto_resolve.py . $w witness/${w}r > notes/auto_resolve_$w.log; tail -1 notes/auto_resolve_$w.log; done
echo "test set font check:"; python3 -I tools/fontkey_check.py . gold/final.tsv | tail -1
python3 -I tools/packets.py . "$M" | tail -1
echo "scores:"; python3 -I tools/cer.py . gold/final.tsv --model ours="$M" --postfix 2>&1 | sed -n '2,11p'
