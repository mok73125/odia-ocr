# Brief: blind diplomatic transcription of printed Odia pages

Read $P/RULES.md first (all of it applies).
P = $P

## Inputs
- Full pages: $P/src/pages/p-NN.png (300 dpi scans of a 1957 Odia booklet).
- Line crops (2x, padded): $P/lines/pNN-LMM.png, and $P/lines/pNN-index.png showing where each crop sits.
  The automatic line split is imperfect (a crop can hold two printed lines, or cut a vowel sign): always
  check against the full page. Crops are a reading aid, not the structure.
- Magnifier: `python3 -I $P/tools/zoom.py <image> <out.png> [x0 x1] [scale]` (x0,x1 = fraction of width).
  Write zooms into your own scratch dir: $P/witness/<YOURWITNESS>/zoom/ .

Do NOT open $P/witness/ocr/, the other witness folder, any OCR text, or archive.org's text. This is a blind reading.
Do NOT look the text up online. Read only the images.

## Method
1. Look at the full page first to see its structure (running header, verse couplets, speaker headings, prose).
2. Read every printed line from its crop; zoom (3–4x, half-width) on ANY character you are not sure of,
   especially: conjuncts, ଯ/ୟ, ବ/ୱ, ଡ/ଡ଼, ଢ/ଢ଼, ଲ/ଳ, ନ/ଣ, ଶ/ଷ/ସ, ଅ/ଆ, ଇ/ଈ, ଉ/ଊ, vowel signs ି/ୀ, ୁ/ୂ, ୃ,
   ଂ (anusvāra) vs ଁ (candrabindu), ଃ, explicit halanta ୍, the reph (ର୍ above), and the danda ।/॥.
3. Transcribe EXACTLY as printed (diplomatic): the print's spelling, its punctuation, its line breaks,
   a line-end hyphen as "-". Never modernise or correct. Unicode Odia, NFC.
4. Uncertainty: write {?A|B} for "probably A, possibly B"; {??} for a character you cannot read; {??word}
   for a whole unreadable word. Be honest: a marked doubt is far better than a confident misreading.

## Output: $P/witness/<YOURWITNESS>/pNN.txt, one file per page, in this exact format
```
# page NN
[header] <running header and page number exactly as printed, or "none">
L01 <printed line 1>
L02 <printed line 2>
...
[footer] <anything printed at the foot, excluding the "Digitized by" credit>
## Notes
- <misprints suspected, unclear spots, layout notes (e.g. "L05–L06 indented couplet"), each with line no.>
```
Line numbers here are YOUR count of printed lines on the page (top to bottom, after the header), not the crop numbers.
Title lines, speaker headings (e.g. ଅର୍ଜୁନ ଉବାଚ) and verse lines each count as a printed line.

Write each page file as soon as it is done. When all your pages are done, write
$P/witness/<YOURWITNESS>/report_<pages>.md: per page, number of lines, number of {?..} marks, the hardest spots,
and "## Handoff". Reply in 3 lines.
