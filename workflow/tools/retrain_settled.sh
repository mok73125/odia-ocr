#!/bin/bash
# After ingesting judged lines: build the training set (old clean lines + agent-settled high-confidence lines),
# add augmented copies, train (leak guard inside pipeline.py), then rebuild packets/scores with the new model.
# usage: bash tools/retrain_settled.sh NAME [MAX_ITER=2000]
set -e; cd "$(dirname "$0")/.."; N=$1; IT=${2:-3000}
python3 -I tools/audit.py . | tail -1
python3 -I tools/build_pairs.py . train/${N}_pairs.tsv
python3 -I tools/augment.py train/${N}_pairs.tsv train/${N}img train/${N}_aug_pairs.tsv 3
# augment.py already writes the original lines too; keep each line id once
cat train/${N}_pairs.tsv train/${N}_aug_pairs.tsv | awk -F"\t" "!seen[\$1]++" > train/${N}_all_pairs.tsv
echo "lines: $(wc -l < train/${N}_pairs.tsv)  with copies: $(wc -l < train/${N}_all_pairs.tsv)"
python3 -I tools/pipeline.py . $N train/${N}_all_pairs.tsv $IT /nonexistent | tail -2
bash tools/rebuild.sh train/models/$N.traineddata | tail -12
