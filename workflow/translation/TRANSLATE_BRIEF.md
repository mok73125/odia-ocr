# Brief: English translation of *Artha Koili* (1957 printing), pages assigned to you

Read $P/RULES.md first and follow it (truth-seeking, attribution, verified/refuted/unverified labels, report coverage).
P = $P

Source text: $P/text/artha_koili_1957.md — the settled diplomatic Odia text, page and line numbered. Line marks:
[m] medium / [l] low confidence (the Odia itself is uncertain there: say so in a note); unmarked = settled.
The text is a cautiśā-style poem (sections run through the alphabet: "X ଅକ୍ଷର ଅର୍ଥ" = "the meaning of the letter X"),
a dialogue of Arjuna and Kṛṣṇa (Śrīhari) glossing the Koili (cuckoo) songs on the body/soul (piṇḍa, jīva, parama).
Lines with the refrain ଲୋ / ଗୋ end a Koili verse.

What to produce: $P/translation/<BATCH>.md with, for each page:
1. The translation, kept line-aligned in verse units (give the line range, e.g. "p05 L01–L02"), faithful and plain;
   do not smooth away repetition or refrains; keep proper names (Kṛṣṇa, Arjuna/Pārtha, Nanda, Mathurā, Balarāma...).
2. Notes, numbered, for: every [m]/[l] line whose uncertainty changes the meaning; misprints (the diplomatic text keeps
   them: e.g. ଛଡ଼ = ଛାଡ଼ "leave", ଗଲାଜୀକ for ଗଲାଜୀବ) — translate the intended word and note the printed form; technical
   terms (piṇḍa, jīva, parama, brahmajñāna, brahmāṇḍa, trikūṭa, triveṇī, bhramara-guphā, haṃsa, śūnya, etc.).
Sources for terms: $P/notes/context_terms.md (each entry labelled V/R/U with its source — cite the source, keep its label,
and never upgrade an R or U claim). Dictionaries: Praharaj, Pūrṇacandra Oḍiā Bhāṣākoṣa page images via
python3 -I $P/tools/dictlookup.py (read its header for usage); the archive.org text of Praharaj is garbled — use the images.
Brooks and Sutton under $P/papers/dict/ are older aids. 1973 edition: $P/witness/G/AK1973_pNN.txt (noisy OCR of Mishra 1973,
pp. 18–35) and images $P/src/ed1973/ — mention a 1973 difference only when it changes the meaning, as "1973 reads X".
- Mark every word sense you are unsure of as (unverified) and say what would settle it. Do not guess silently.
- Separate what a source says from your own interpretation. No claims about the author or doctrine beyond what a cited
  source supports; authorship of Artha Koili is disputed (see context_terms §0) — call the speaker "the poet".
- Edit no file except your own output. Final message: short summary + list of open questions + coverage.

## Output layout (added 2026-10-27, so no publication clean-up pass is needed)
Write the section exactly as readers will see it:
- `## Pages A–B`, then `### Page NN` per page; each passage starts with a bold label `**pNN Lxx–Lyy.**` (always with the page prefix), ending in `\`, then one verse line per printed line, each ending in `\` except the last.
- Notes go under `#### Notes to pages A–B`, numbered (1), (2)… in the text.
- No working remarks in the section: no reviewer/draft/batch/brief/house-style names, no file names, no change history ("earlier I said…"). Working remarks, open questions and coverage go in a separate `## Handoff` section, which is dropped on publication.
- Define J ("the settled transcription") and CT ("our survey of the secondary literature") at first use.

## Shared source crops
Before cropping a dictionary page or 1973 page, look in sources/crops/ (names: `pr_v<vol>_<leaf>_<headword>.png`, `m1973_e<page>_<what>.png`). Save every crop you make there under that name, and add one line to sources/crops/INDEX.tsv: file, source, what you read on it, your name. Re-use an existing crop instead of cutting a new one; if you read it differently from the INDEX line, say so in your handoff.
