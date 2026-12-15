# Brief: settle the reading of printed lines from evidence packets (1957 print of Artha Koili)

Read $P/RULES.md first and follow it. P = $P
DO NOT open anything under $P/gold/, $P/notes/disputes*, or $P/STATUS.md.
Calibrate confidence honestly: in the pilot, lines marked high had 0 errors; keep it that way — mark medium/low whenever a
spot rests on sense, a broken letter, or an unverified shape. High-confidence lines become OCR training data.

For each line assigned to you, open $P/packets/pNN-LMM.md and the image $P/packets/pNN-LMM.png.
- The image shows the printed line with each ink shape boxed. GREEN label = a VERIFIED shape (its reading is in
  $P/notes/fontkey/rules.tsv — trust it). RED "?Cn" = unverified shape (decide it from the image).
- The packet lists readers A and B (some doubts already settled by verified rules), machine readings, 1973-edition hints
  (an edited later printing: right ~86% of the time, but it modernises spelling — use it for WHICH WORD, never for how
  1957 printed it), and FONT-CHECK FLAGS: a flag means a verified printed shape is missing from that reading, so that
  reading is wrong at that letter.
- Goal: the DIPLOMATIC text — exactly what 1957 printed, misprints included (e.g. if no ā bar is printed, write none).
- Each packet also has 4x close-ups pNN-LMM_z1/_z2/_z3.png (left/middle/right thirds) — use these before zoom tools.
- To look closer: python3 -I $P/tools/zoom.py ... or crop $P/src/pages/p-NN.png yourself (line images: $P/lines_v2/).
  To see every other occurrence of a shape: python3 -I $P/tools/shape_search.py $P --cluster Cn OUT.png
- Work only on the spots where readings differ or are flagged; where all agree and nothing is flagged, confirm quickly.

Report one TSV row per line in your final message:
  page <TAB> line <TAB> your reading <TAB> confidence (high/medium/low) <TAB> short evidence for each decided spot
Edit no project files EXCEPT your own output file: write the TSV (no header, tab-separated, page as pNN) to
$P/judge/out/<BATCH_NAME>.tsv (the batch name is given in your task). Also put it in your final message.
Confidence scale (use it the same way as everyone else): high = every spot settled by a GREEN verified shape or
by an unambiguous clear print; medium = at least one spot rests on an unverified shape you checked on its sheet;
low = a spot rests on sense/1973 only, or a letter is broken beyond recognition. Also report roughly how many tool calls you used per line.


Broken letters: run `python3 -I tools/fit_broken.py $P --at PAGE X0 Y0 X1 Y1 L1,L2,.. OUT.png` (page pixel box; letters must have rules in notes/fontkey/rules.tsv). Use the rec score for broken glyphs (measured 83% right with 40% erased). Add --check: it first reports how reliably the score separates those letters on known occurrences (some letters contain others: ହି = ହ + tail, ବ = ଚ + stroke, so the smaller letter ties). Report the numbers and look at the image; a near tie is undecidable unless --check shows the tie is itself informative. Write no one-off crop/score scripts if a tool already does it (tools/ README lines are at the top of each file).
