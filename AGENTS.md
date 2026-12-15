# Notes for AI agents

This repo holds a Tesseract 5 line-recognition model for old letterpress Odia. It started with one book (*Artha Koili*, 1957) and has not been tested on any other text. Read `README.md` first, especially "Read this first".

## Using it

1. Needs Tesseract 5, `poppler-utils`, and `pip install -r requirements.txt`. If you have no shell or cannot reach GitHub, say so to the user instead of guessing at output.
2. Follow the quick start in `README.md`: split a page into lines with `tools/segment.py`, read a line with `tools/ocr_line.py`.
3. The model is **not reliable**: about 1 character in 10 was wrong on its own book, and other books are untested. Never present its output as finished text.
4. Look at each line image and compare it with the output. Report disagreements to the user; do not silently accept either reading.
5. The model has no usable confidence score.

## Improving it

- To adapt it to another book, fine-tune it on lines of that book whose text is settled. `workflow/WORKFLOW.md` describes the process we used; `examples/run_example.sh` runs its machine-only stages on a synthetic project and shows the folder layout. The AI-agent stages (briefs, judging) were not re-run in this repo, and the real book's data is not included.
- Test only on lines the model was not trained on. Say who checked the reference text.
- Record each retrained model as a new row in `RESULTS.md`, including worse results.
- Do not add a book's text or page images to this repo unless you know it is public domain or you have permission. Say where that was established.
- Do not claim a score you did not measure.

## Licence

Apache-2.0. The model is a modified version of the Apache-2.0 `tessdata_best` Odia model (see `NOTICE.md`).
