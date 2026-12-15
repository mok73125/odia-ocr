# Synthetic example project

`run_example.sh` builds a small project from **random Odia syllables** rendered with a system font (no book text, no scans), then runs the machine-only stages of the workflow on it. It shows the folder layout the tools expect and checks that they run.

```bash
bash examples/run_example.sh example_project     # about 2 minutes
```

Needs Tesseract 5 with the training tools (`lstmtraining`, `combine_tessdata`), `pip install -r requirements.txt`, and internet to fetch the stock Odia model. If you have two Tesseract builds and training fails with "Cannot read box data", set `TESSERACT=/path/to/the/other/tesseract`.

**The scores are meaningless.** The text is random, the set tiny, the font a different one. On the last run (15 December 2026) the stock model scored 34.9% character error on the 56 held-out synthetic lines, a 300-iteration fine-tune 29.7%, and the augmented experiment 48.5%. Do not read anything into these.
