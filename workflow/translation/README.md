# Translation-side tools

Scripts and the brief we used to turn the settled Odia text into an English translation in batches, check it, and keep a published document in step with the local drafts. **The translation itself is not published here** (it is unfinished and not yet reviewed).

**Status:** `assemble_translation.py`, `check_translation.py`, `doc_section.py` and `fixes_to_doc_ops.py` were run on a toy two-line draft on 15 December 2026 and ran without error. `doc_drift.py` and `prepare_doc_edit.sh` were not run here. The brief (`TRANSLATE_BRIEF.md`) was written for AI agents and is a record of how the work was done.

**Project-specific parts to change for another book:**
- File names in the tools (`translation/t1.md`..`t4.md`, `t1_doc_part1.md`, ... and `text/artha_koili_1957.md`) and the seven key terms in `check_translation.py`.
- `fixes_to_doc_ops.py` and `doc_drift.py`/`prepare_doc_edit.sh` are written for the Claude Docs tool (a published document edited by find-and-replace); the document and section ids are placeholders (`<YOUR DOC ID>`).
- `TRANSLATE_BRIEF.md` points to local files that are not in this repo (term notes, dictionary page images, the 1973 edition's OCR). Those dictionaries and the 1973 edition are other people's works; this repo holds none of them.

Folder layout, `$P` and the rest are as in `../README.md`.
