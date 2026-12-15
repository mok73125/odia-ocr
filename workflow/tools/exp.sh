#!/bin/bash
# One training experiment, end to end, replacing tonight's one-off scripts (speed_test*.sh, queue_med.sh,
# dev_compare.sh, dev_med_long.sh, noise_test.sh): copies -> train -> score on dev (choose with this) and gold
# (report only) -> one row in train/experiments.tsv with every setting, so results document themselves.
# usage: tools/exp.sh NAME PAIRS.tsv [ITERS=800] [AUG_SEED=1] [THREADS=2] [LR=0.002]
# Run it through tools/job.sh to run in the background; two at once with THREADS=1 uses both cores.
cd "$(dirname "$0")/.."
n=$1; pairs=$2; it=${3:-800}; seed=${4:-1}; th=${5:-2}; lr=${6:-0.002}
AUG_SEED=$seed python3 -I tools/augment.py $pairs train/${n}_img train/${n}_aug.tsv 3 >/dev/null
# augment.py already writes the original lines too; keep each line id once (duplicates were built in parallel and corrupted each other)
cat $pairs train/${n}_aug.tsv | awk -F"\t" "!seen[\$1]++" > train/${n}_all.tsv
s=$(date +%s)
OMP_THREAD_LIMIT=$th LSTM_EXTRA="--learning_rate $lr --reset_learning_rate" python3 -I tools/pipeline.py . $n train/${n}_all.tsv $it /nonexistent > train/${n}_run.log 2>&1
e=$(( $(date +%s) - s )); m=train/models/$n.traineddata
sc() { python3 -I tools/cer.py . $1 --model $n=$m --postfix 2>/dev/null | awk -v n=$n '$1==n {print $3"\t"$4}'; }
[ -f train/experiments.tsv ] || printf 'name\tpairs\tlines\titers\taug_seed\tthreads\tlr\tseconds\tdev_cer\tdev_wer\tgold_cer\tgold_wer\tmodel_md5\n' > train/experiments.tsv
printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' $n $pairs $(wc -l < $pairs) $it $seed $th $lr ${e} "$(sc gold/dev.tsv)" "$(sc gold/final.tsv)" $(md5sum $m | cut -c1-8) >> train/experiments.tsv
tail -1 train/experiments.tsv
# free the ~500 MB working folder once the model is saved (2026-10-27: ~40 runs filled the 28 GB allowance);
# KEEP_WORK=1 keeps it (needed only to continue training from a checkpoint)
[ -f "$m" ] && [ "$KEEP_WORK" != 1 ] && rm -rf "train/$n" "train/${n}_img"
