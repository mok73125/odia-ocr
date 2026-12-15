# Workflow scripts

These are the scripts and briefs used to build the training text for the model in `../model/`: two independent AI readers plus machine OCR read each line, disagreements go through evidence packets and a judge round, settled lines become training pairs, and the model is retrained and audited.

**Read this first**

- **Machine-only stages were run, on synthetic data.** `../examples/run_example.sh` builds a small project from random Odia syllables (no book content) and runs them. They ran without error. The scores it prints mean nothing; the run only shows the tools work and which files they expect. Last run: 15 December 2026, Tesseract 5.3.4.
- **The AI-agent stages were not run here.** Reader and judge briefs (`briefs/`), `judge_ingest.py` and the evidence-judging loop were used on the original book but not re-run in this repo. Treat them as a record of what we did.
- **Not run at all on the synthetic project:** `kfold*.sh`, `retrain_settled.sh` (changed, not run), `--trim` scoring (`trim_crop.py` itself was run on two lines), the shape-search and rule tools (`shape_*`, `candidate_sheet.py`, `rule_*`, `fit_broken.py`, `split_cluster.py`, `cluster_words.py`), and about 25 smaller helpers. They compile, nothing more is claimed.
- **The data is not here.** No page images, settled text, gold lines, training pairs or checkpoints of the real book are included. The 1957 font-key rules in `fontkey/` apply to that one printing.
- **Translation-side tools** are in [`translation/`](translation/).

## What ran, and what had to change

Run on the synthetic project, in this order: `segment.py`, `build_pairs.py`, `cer.py`, `pipeline.py` (with `ft_prepare.py`), `augment.py`, `exp.sh`, `fontkey.py`, `auto_resolve.py`, `packets.py`, `fontkey_check.py`, `audit.py`, `build_text.py`, `map_lines.py`, `round_done.sh` (nothing to ingest), `package_ocr.sh`. Problems found, and what was done:

- **Two Tesseract builds on one machine:** one failed with "Cannot read box data" when making training data; the other worked. The scripts now use the `TESSERACT` environment variable if set (`ft_prepare.py`, `map_lines.py`, `ocr_cache.py`).
- **Training needs `tools/tessdata/configs/`** (copied from your Tesseract install) next to `ori.traineddata`. Without it, `lstm.train` cannot be found.
- **Hardcoded page ranges (2–14, from the original book)** are replaced by "every `src/pages/p-NN.png` present" in `fontkey.py`, `glyphs.py`, `map_lines.py`, `align.py`, `align2.py`, `packets.py`, and for `segment.py` by every image matching the pattern.
- **Duplicate training rows:** `exp.sh` and `retrain_settled.sh` added the original lines twice (`augment.py` already writes them). Duplicates were built in parallel and corrupted each other: on the synthetic data an experiment scored 90% error before the fix and 48% after. Fixed by keeping each line id once. `retrain_settled.sh` was edited the same way but not run.
- **Line map overwritten:** `map_lines.py` rewrote `notes/linemap.tsv` from only the pages you gave it, wiping the other pages. It now keeps the rows of pages you didn't give (checked: running it on page 2 left all 112 rows).
- **Lines that fail to become training files:** 3 of the 56 synthetic lines (plus augmented copies) printed `FAILED <id>` in `ft_prepare.py`. Cause found for two of them: the raw crop held a sliver of the neighbouring line, and Tesseract produced no training file; the same lines trimmed with `trim_crop.py` built fine (checked on p01 L07 and p03 L07; the third, an augmented copy of a line that otherwise worked, was not looked into). So train on trimmed crops, as the real model was. `ft_prepare.py` now says so in its FAILED message.

## Folder layout the scripts expect (`$P`)

| Path under `$P` | Used for |
|---|---|
| `src/pages/` | page images |
| `lines_v2/`, `lines_trim/` | segmented (and trimmed) line images |
| `notes/linemap.tsv`, `notes/fontkey/` | line map; ink-shape rules |
| `witness/` (`J`, `G`, `L`, `A`, `M`, `ocr`, ...) | each reader's transcription |
| `judge/`, `judge/out/`, `judge/corrections.tsv` | judge rounds and by-hand corrections |
| `gold/final.tsv`, `gold/dev.tsv` | settled lines; development lines |
| `text/artha_koili_1957.md` | assembled text |
| `train/` (`ori.lstm`, `models/`, `ocr_cache/`, `settled_pairs.tsv`) | Tesseract fine-tuning |
| `tools/` | these scripts |

## Contents

- `tools/`: 61 scripts (segmentation, trimming, CER/WER scoring, k-fold, alignment, font-key checks, packets, judge ingest, training prep).
- `briefs/`: instructions given to the AI readers and judges. Their file references use `$P`.
- `WORKFLOW.md`: the step-by-step process and the lessons recorded during the work.
- `fontkey/`: ink-shape rules for the 1957 printing.

Start with `WORKFLOW.md`, then `../examples/run_example.sh` to see the folder layout filled in.
