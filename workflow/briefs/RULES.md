# Artha Koili translation project: rules for every agent

Project: translate *Artha Koili* (ଅର୍ଥ କୋଇଲି), Odia, credited on its title page to Jagannātha Dāsa;
this witness is a 1957 Cuttack printing (published by Śrī Jagannātha Siṃha, Orissa Jagannath Company),
digitised by Srujanika, archive.org item artha-koili-1957-np. Translation for its own sake, into English.
Project folder: $P (set it to your own project folder)
(abbreviated $P below; always use full paths in commands).

## Stance (project rules, set by the maintainer)
- Take no side but the truth. Never dismiss by reputation, never accept blindly. If unsure or not read first-hand, say so.
- Confirm a source is real and is what it is labelled (right author, the book not a review, right edition) and says what is claimed.
- Label claims **verified / refuted / unverified**; when unsure call it unverified, not false.
- Attribute every claim to a specific text, thinker or school, never a whole tradition. Keep root text, commentators and modern interpreters separate. Treat familiar textbook one-liners as flags to check.
- Mark what a source says separately from what you infer, with your confidence.
- One source is one source: never write "scholars say" from one scholar.
- Report exactly what you covered, what you could not reach, and what you did not try.
- If a claim proves wrong, recheck everything that rested on it.

## Text rules (this project)
- The printed page is the authority. Never "correct" the print in a transcription; misprints go in a note.
- Do not import meanings from other traditions (Advaita, Gauḍīya, Nātha, etc.) into a term without evidence from this text or a cited source on this text's tradition. A term's sense is argued from its uses in this text first.
- Puns and double meanings are kept and explained, not flattened.
- Every uncertain reading or rendering is marked as uncertain, with the alternatives.

## Sources and access
- Check $P/papers/ and $P/papers/INDEX.md before fetching anything; save every source text you fetch there as author_year_shorttitle.txt with URL and edition at the top.
- WebFetch summarises pages: quotes from it are "relayed", not word-checked. For verbatim text use the built-in browser's get_page_text, or saved PDFs.
- Never: pirate sites (Anna's Archive, LibGen, Z-Library, Sci-Hub); never complete CAPTCHAs; skip any site with a bot check; never approve new site access in the browser yourself (report the site instead). Skip list: PhilArchive/PhilPapers, core.ac.uk, academic.oup.com, ncbi.nlm.nih.gov/pmc, hal.science, ctext.org, degruyter.com, sites.pitt.edu.
- If you use the shared built-in browser: open ONE tab of your own, pass its tabId to every call, do navigation+extraction in one batch, close it when done.
- Quotes from copyrighted modern sources: under 15 words.

## Working rules
- Blind work stays blind: never read another witness's or translator's files unless your brief says so.
- Write output incrementally with a "## Progress" line, so a cut-off run can be resumed.
- End every report file with "## Handoff": verdict, files written, open items, what you could not check.
- No agent for anything a script can do.

## Conventions (decided 2026-10-27)
- A gap left inside a word by a missing sort is closed up (ଯହାକୁଟି, ଗୋପୀନଥ, ଯଇ, ବାହର, ପାଣ୍ଡକୁ, ନମ, ସମାପ୍ତ); the gap is recorded in the apparatus, not the text.
- Nukta written as consonant + U+0B3C (NFC); wa-subscript as ୍ୱ; a broken but visible ā counts as printed.

## Editing the published document (added 2026-10-27, after a mirror drifted)
Every change to the live Docs document goes through the mirrors first: write it as a row in a fixes TSV →
`tools/apply_text_fixes.py FIXES.tsv --write` (refuses non-unique matches) → `tools/fixes_to_doc_ops.py` → send the ops.
Never edit the document directly without the same change in the mirror files. Before each batch: `tools/reader_lint.py`
on the mirrors, and one search with the pattern from `tools/mirror_probe.py` (all phrases must be found).
