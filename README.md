# Odia letterpress OCR (started with *Artha Koili*, 1957)

A Tesseract 5 line-recognition model for **old letterpress Odia**. The project's aim is a free, improvable Odia OCR for old printed books, for people and for AI tools. It **started with one book**, *Artha Koili* (ଅର୍ଥ କୋଇଲି), the 1957 Cuttack printing, and this first model was trained only on that book. It has **not yet been used on any other text**. It reads **one printed line of text at a time** and returns Unicode Odia.

The plan is to retrain it on further Odia books as their text is checked, and to publish each result here.

> **Read this first**
> - The training text was settled by **AI agents** reading the page images. **No fluent Odia reader has checked it**, so error figures below are measured against unchecked reference text.
> - This first model knows **one typeface from one book**. On other books expect worse results unless you fine-tune it on that book. This was not tested here.
> - About **1 character in 10 is still wrong on this book**. Treat output as a draft to correct against the image, not as finished text.

## What it is for

- A first draft when transcribing this book, or books set in the same type, with a human correcting the result.
- A starting point for fine-tuning on another old Odia book.
- A baseline for comparing other Odia OCR systems on old print.

Not for: unattended production use, or text where a wrong letter matters (scholarship, law) without checking against the page.

## Quick start

Needs Tesseract 5 (tested with 5.3.4), `poppler-utils`, and `pip install -r requirements.txt`.

```bash
pdftoppm -gray -r 300 -png book.pdf pages/p        # pages/p-01.png, p-02.png ...
python3 tools/segment.py pages lines 05            # cuts page 05 into lines/p05-L01.png ...
python3 tools/ocr_line.py lines/p05-L13.png        # prints: file name <TAB> Odia text
```

Notes:

- `ocr_line.py` trims each line image to its own text band by default (the model was trained that way). Add `--no-trim` to read the image as given; try both on your pages, because the evidence is mixed (see results).
- `segment.py` is the line splitter used for this scan. It skips the top 2% and bottom 4.5% of each page (this scan's frame and digitiser footer) and expects files named `p-NN.png`; use `--pattern=` for other names. Automatic splitting is imperfect: a crop can hold two lines or cut a vowel sign. For other books you may need your own line splitter.
- Output keeps ASCII `|` and `||` mapped to the danda `।` and double danda `॥`. Spelling is whatever the print shows, misprints included.
- The model gives **no confidence score** you can rely on. If you are an AI agent using this: view the line image, compare with the output, and report disagreements instead of silently accepting either.

## Measured results

Character error rate (CER, lower is better). "Reference" means the text each score is measured against.

| What | Result | Status |
|---|---|---|
| 48 test lines of this book, kept out of training | this model **9.3%** CER, 26.9% word error | reported by the training run; not re-run here. Reference text: AI-agent-settled, unchecked by an Odia reader |
| Same 48 lines, other systems | Google Lens ~24.8% CER, Google Drive ~25.6%, stock Tesseract `ori` ~41.8% | same source and caveats |
| Trimmed vs untrimmed line images | 5-fold cross-validation on 200 lines: 6.6% trimmed vs 11.0% untrimmed (p<0.001). On the 48 test lines: 9.3% trimmed vs 6.6% untrimmed (p=0.08, within chance) | reported by the training run |
| Informal spot check: 10 random lines from pages 5–10 (316 characters) | this model 10.1% (untrimmed) / 14.9% (trimmed); Odia Lens model 37.7% / 45.9%; stock `tessdata_best` `ori` 44.9% / 48.1% | done once by hand, against the maintainer-side reading of the print, not checked by an Odia reader; some of these lines may have been in the training set. Not reproducible from this repository |

The training run itself recorded that final models trained with the same settings on slightly different data scored anywhere from 7.8% to 12.8% on the test lines, so treat 9.3% as one draw, not a fixed property.

Errors seen in a 3-line trial: ଳ read as ଲ, ଁ read as ି, a stray extra vowel sign, and କ read as ଜ.

AI agents: see [`AGENTS.md`](AGENTS.md). Each retrained model is added to [`RESULTS.md`](RESULTS.md).

## How it was made

- Base: `ori.traineddata` from [tesseract-ocr/tessdata_best](https://github.com/tesseract-ocr/tessdata_best).
- Training data: 200 lines of the 1957 printing whose readings were settled with high or medium confidence, each with 3 distorted copies; line images trimmed to their text band. The 48 test lines were never used for training.
- Settings: Tesseract LSTM fine-tuning, learning rate 0.002 with `--reset_learning_rate`, 2400 iterations, a single run.
- The reference readings came from independent AI readers, letter-shape checks and judging rounds, run by Claude (Anthropic) agents under the maintainer's direction. The scripts and briefs are in [`workflow/`](workflow/); the machine-only stages were run on a synthetic project ([`examples/`](examples/)), the AI-agent stages were not re-run, and the real book's data is not included (see `workflow/README.md`). Translation-side tools are in `workflow/translation/`.
- The training lines, page images and reference text are **not included**. The model, the OCR scripts in `tools/`, the workflow in `workflow/`, and this card are.

## Source book

*Artha Koili*, credited on its title page to Jagannātha Dāsa; the 1957 Cuttack printing published by Śrī Jagannātha Siṃha, Orissa Jagannath Company. Scan digitised by Srujanika, on archive.org as `artha-koili-1957-np`.

## Licence

Apache-2.0 (see `LICENSE` and `NOTICE.md`). The model is a modified version of the Apache-2.0 `tessdata_best` Odia model.
