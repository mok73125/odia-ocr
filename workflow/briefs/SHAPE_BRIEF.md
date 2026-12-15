# Brief: propose readings for unconfirmed letter shapes (type sorts) in the 1957 print

Read $P/RULES.md first and follow it (P = $P).
Context: the 1957 letterpress was split into ink shapes and clustered by shape; each cluster Cn is (ideally) one piece of type.
Confirmed readings so far: $P/notes/fontkey/rules.tsv (VERIFIED) and $P/notes/fontkey/CONVENTIONS.md (draft font notes; items not
marked VERIFIED there are unconfirmed — do not rely on them).

Your job: for EACH cluster assigned to you, open its sheet $P/notes/fontkey/todo/C<n>.png (every occurrence boxed in red, with
page and y), and decide what that piece of type reads as. Where the sheet crop is too small, zoom with:
  python3 -I $P/tools/shape_search.py $P --cluster C<n> OUT.png   (or tools/zoom.py), and see the whole line in $P/lines_v2/.
Reader transcriptions of each page: $P/witness/A/pNN.txt, $P/witness/B/pNN.txt (format "L01 text"; {?X|Y} = doubt).

For each cluster report ONE row:
  C<n> <TAB> reading (Odia, or "ā-bar", "danda", "mixed: X/Y", "fragment", "unsure") <TAB> confidence (high/medium/low)
  <TAB> evidence: 3-6 words where it occurs, decisive ones first, and what rules out the nearest look-alike.
Rules:
- A cluster is ONE reading only if EVERY occurrence fits it. If occurrences differ (two letters, or a letter + a fragment), say "mixed"
  and list which occurrences are which. Do not force a single reading.
- Decide from the shape and from words that only make sense one way; do not trust the readers' spelling on its own (they made
  systematic errors, e.g. ହୁ for ହି). Say when your reading rests on sense rather than shape.
- Note fused forms (a vowel sign cast onto the consonant, e.g. ଲା, ଚା, ହି) explicitly: give the full reading the piece prints.
- Do not edit any project file. Put your table and a short coverage note (which clusters done, which not) in your final message.
