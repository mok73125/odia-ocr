# Brief: second look / spot check of settled lines (1957 print of Artha Koili)

Follow $P/JUDGE_BRIEF.md (read it and RULES.md first) with these differences.
P = $P

SECOND-LOOK batch: each line already has a reading by an earlier agent in $P/witness/J/settled.tsv
(columns: page, line, reading, confidence, evidence). Do NOT trust it: first read the packet and image yourself, decide every
doubtful spot, THEN compare with the earlier reading. Where you differ, look again and say which is right and why.
Since the first round, more shapes are verified (packets were rebuilt: green labels, and "Unverified shapes on this line
and words each occurs in elsewhere" lists) — use them.
SPOT-CHECK batch: lines where both readers agreed and nothing was flagged. Check each against the image quickly; report it
unchanged if it is right, or corrected.

Extra column in your TSV: after evidence, add "agree" or "changed: <what and why>" relative to the earlier reading
(for spot-check lines, relative to reader A in the packet).
Write your TSV to $P/judge/out/<BATCH_NAME>.tsv as JUDGE_BRIEF says.

Shared crops (added 2026-10-27): the packets already contain three zooms per line (pNN-LMM_z1..z3.png): use them before
making new ones. Save any new zoom of a line or letter in sources/crops/ (name: line_pNN_LMM_<what>.png) with a line in
sources/crops/INDEX.tsv: the folder is for every crop, not only dictionary pages.


Broken letters: run `python3 -I tools/fit_broken.py $P --at PAGE X0 Y0 X1 Y1 L1,L2,.. OUT.png` (page pixel box; letters must have rules in notes/fontkey/rules.tsv). Use the rec score for broken glyphs (measured 83% right with 40% erased). Add --check: it first reports how reliably the score separates those letters on known occurrences (some letters contain others: ହି = ହ + tail, ବ = ଚ + stroke, so the smaller letter ties). Report the numbers and look at the image; a near tie is undecidable unless --check shows the tie is itself informative. Write no one-off crop/score scripts if a tool already does it (tools/ README lines are at the top of each file).
