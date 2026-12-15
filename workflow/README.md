# Workflow scripts (not tested end to end)

These are the scripts and briefs used to build the training text for the model in `../model/`: two independent AI readers plus machine OCR read each line, disagreements go through evidence packets and a judge round, settled lines become training pairs, and the model is retrained and audited.

**Read this first**

- **Never run end to end outside the original session.** Every `.py` file compiles and every `.sh` file passes `bash -n`. That is all that has been checked.
- **The data is not here.** No page images, line images, settled text, gold/dev lines, training pairs or checkpoints are included, so most scripts cannot run until you supply your own.
- **Paths were rewritten.** Absolute paths from the original session were replaced by `$P` (your project folder). Some scripts may still assume the original layout.
- **The 1957 book rules are specific to one book.** `fontkey/rules_artha_koili_1957.tsv` and the briefs describe that one printing's typeface.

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

- `tools/`: 61 scripts (segmentation, trimming, CER/WER scoring, k-fold, alignment, font-key checks, packets, judge ingest, training prep). Translation- and live-document scripts are left out.
- `briefs/`: instructions given to the AI readers and judges. Their file references use `$P`.
- `WORKFLOW.md`: the step-by-step process and the lessons recorded during the work.
- `fontkey/`: ink-shape rules for the 1957 printing.

Start with `WORKFLOW.md`. Only `tools/segment.py` and `tools/trim_crop.py` are also used by the quick start in the main README, and they were run there.
