#!/bin/bash
# Build a SYNTHETIC project (random Odia syllables, no book content) and run the machine-only stages of the workflow on it.
# The scores it prints are meaningless: the text is random and the data tiny. What it shows is that the tools run and
# which files and folders they expect. Needs: Tesseract 5 WITH training tools (lstmtraining, combine_tessdata),
# python3 with pillow, opencv-python-headless, numpy, and internet access to fetch the stock Odia model.
# usage: bash examples/run_example.sh [PROJECT_DIR=example_project]
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"; P="${1:-example_project}"
# Some machines have two tesseract builds and only one can make training data (the other fails with "Cannot read box data").
# Set TESSERACT to the full path of one that works, e.g. /usr/bin/tesseract.
export TESSERACT="${TESSERACT:-$(command -v tesseract)}"
TD="$($TESSERACT --list-langs 2>&1 | sed -n 's/.*"\(.*\)".*/\1/p' | head -1)"   # the stock tessdata folder, for its configs/
[ -d "$TD/configs" ] || { echo "cannot find tesseract configs/ in '$TD'"; exit 1; }
python3 -I "$HERE/examples/make_example_project.py" "$P"
cp -r "$HERE/workflow/tools" "$P/tools"; mkdir -p "$P/tools/tessdata"; cp -r "$TD/configs" "$P/tools/tessdata/configs"
curl -sSL -m 180 https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/ori.traineddata -o "$P/tools/tessdata/ori.traineddata"
cd "$P"; export OMP_THREAD_LIMIT=2
echo "== 1. split pages into lines";      python3 -I tools/segment.py src/pages lines_v2 | tail -1
echo "== 2. training pairs";              python3 -I tools/build_pairs.py . train/ex_pairs.tsv
echo "== 3. stock model on the held-out lines"; python3 -I tools/cer.py . gold/final_agreed.tsv --model stock=tools/tessdata/ori.traineddata --postfix | grep -E "^method|^stock"
echo "== 4. fine-tune (300 iterations) and score"; python3 -I tools/pipeline.py . ex1 train/ex_pairs.tsv 300 | grep -E "^ex1|^model"
echo "== 5. shape clusters, evidence packets"; python3 -I tools/fontkey.py . | head -1
python3 -I tools/auto_resolve.py . A witness/Ar | tail -1; python3 -I tools/auto_resolve.py . B witness/Br | tail -1
python3 -I tools/packets.py . train/models/ex1.traineddata | tail -1
echo "== 6. checks and text";             python3 -I tools/audit.py . | tail -1; python3 -I tools/build_text.py . text_out.md
echo "== 7. one experiment row (augmented copies)"; bash tools/exp.sh ex2 train/ex_pairs.tsv 600 | tail -1
