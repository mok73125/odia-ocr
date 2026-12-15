#!/bin/bash
# Bundle our book-trained Odia OCR + the pipeline tools into one archive for reuse on the next book.
# usage: [TRIM=1] NLINES=n ITERS=n bash tools/package_ocr.sh MODEL_NAME   (NLINES/ITERS: the training run's real values)   -> dist/odia-ocr-<MODEL_NAME>.tgz
set -e; cd "$(dirname "$0")/.."; M=$1; D=dist/odia-ocr-$M; rm -rf $D; mkdir -p $D/tools $D/model $D/fontkey
cp train/models/$M.traineddata $D/model/
cp tools/*.py tools/*.sh $D/tools/
cp notes/fontkey/rules.tsv $D/fontkey/rules_artha_koili_1957.tsv
cp RULES.md WORKFLOW.md JUDGE_BRIEF.md SECOND_BRIEF.md SHAPE_BRIEF.md TRANSLATE_BRIEF.md TRANSCRIBE_BRIEF.md $D/ 2>/dev/null || true
TF=; TRIMNOTE=; [ "$TRIM" = 1 ] && TF=--trim && TRIMNOTE="
line images trimmed to their own text band (tools/trim_crop.py; 5-fold cross-validation on 200 lines: 7.9% vs 12.2% untrimmed)"   # TRIM=1: the model was trained on trimmed line images (tools/trim_crop.py), so score and use it that way
SCORE=$(python3 -I tools/cer.py . gold/final.tsv --model $M=train/models/$M.traineddata --postfix $TF 2>/dev/null | grep "^$M " || true)
USE="tesseract LINE.png - --psm 7 --tessdata-dir model -l $M"; [ "$TRIM" = 1 ] && USE="python3 tools/trim_crop.py LINE.png LINE_t.png && tesseract LINE_t.png - --psm 7 --tessdata-dir model -l $M   (this model was trained on line images trimmed to their own text band; untrimmed images read worse)"
cat > $D/README.md <<EOR
# Odia letterpress OCR, trained on Artha Koili (1957)

Model: model/$M.traineddata — Tesseract LSTM fine-tuned from tessdata_best 'ori' on line images of this book
(${NLINES:-?} agent-settled lines, high + medium confidence, each with 3 distorted copies; the 48 test lines never used for training;${TRIMNOTE}
learning rate 0.002 with --reset_learning_rate, ${ITERS:-?} iterations, OMP_THREAD_LIMIT=2 — see train/experiments.tsv for how these were chosen).

Measured on the 48 held-out test lines of this book (character / word error %, lower is better):
    $SCORE
    (for comparison on the same lines: Google Lens ~24.8 / 57.0, Google Drive ~25.6 / 52.8, stock Tesseract ~41.8 / 75.2)
These numbers are for THIS book's typeface; on a different book expect worse until it is fine-tuned on that book.

Use: $USE   (then map ASCII '|' '||' to । ॥)

Pipeline for a new book (tools/): segment.py (lines) -> fontkey.py (shape clusters) -> readers/agents -> auto_resolve.py,
fontkey_check.py, fontkey_words.py, propose_fixes.py -> packets.py -> judge_ingest.py / round_done.sh -> build_pairs.py ->
retrain_settled.sh -> audit.py. Font-key rules are per typeface: rules_artha_koili_1957.tsv is a starting point only.
EOR
tar -czf dist/odia-ocr-$M.tgz -C dist odia-ocr-$M; ls -la dist/odia-ocr-$M.tgz
