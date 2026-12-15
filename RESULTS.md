# Results log

One row per model release. Add a row every time a model is retrained, so progress (or regress) can be checked later. Always say what text the score was measured on and who checked that text.

Character error rate (CER): lower is better. Word error rate (WER) where recorded.

| Model file | Date | Trained on | Test text | CER | WER | Reference checked by | Notes |
|---|---|---|---|---|---|---|---|
| `final6_trim2400` | Oct 2026 (published Dec 2026) | 200 lines of *Artha Koili* (1957), 3 distorted copies each, trimmed | 48 lines of the same book, held out | 9.3% | 26.9% | AI agents only; no Odia reader | One run. The training run recorded 7.8%–12.8% for same-settings runs on slightly different data. Scores were reported by that run, not re-run when published. |

## Rules for adding a row

1. Test on lines the model was **not** trained on. If you cannot guarantee that, say so in Notes.
2. Name the book and typeface. A score on one book says nothing about another.
3. Say who checked the reference text. Unchecked reference text can be wrong in either direction.
4. Report a book the model has never seen as its own row; no such test has been done yet.
5. Keep failed or worse results in the log.
