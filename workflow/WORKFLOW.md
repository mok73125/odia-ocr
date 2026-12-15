# Running this on the next book (written 2026-10-27, from the Artha Koili run)

What worked, in order, with the measured reason for each choice. P = project folder. Every tool prints its usage in
its first lines.

## 1. Text (transcription)
1. `segment.py` → line crops; `map_lines.py` → notes/linemap.tsv (reader line ↔ crop; they differ when a page has a
   running head: check this first, it caused mislabelled checks here).
2. Two independent readers (agents, TRANSCRIBE_BRIEF.md) + machine OCR (our model via `ocr_cache.py`, Drive, Lens).
   Readers beat machines by far (5.3% vs 12–25% error); a machine-only vote does not help (vote_test2: 12.2%).
3. Shape key: `fontkey.py` (clusters) → propose readings → `rule_precheck.py` (filters against trusted words) →
   sheet check by eye with `shape_grid.py` → add to notes/fontkey/rules.tsv. Never rule without the sheet look
   (automatic labelling was 68% right). Mixed clusters: `split_cluster.py`, or a "X|Y" rule if one sort serves two letters.
4. `auto_resolve.py`, `fontkey_check.py`, `fontkey_words.py`, `propose_fixes.py` (suggests fixes; do not apply
   automatically: on OCR output it fixed 3 lines and broke 3).
5. Judging rounds: `packets.py P [MODEL|-]` (evidence per line) → agents with JUDGE/SECOND briefs → `round_done.sh`
   (ingest + corrections + checks + audit). `judge/corrections.tsv` is re-applied after every ingest.
6. `audit.py` after every round: linemap, leaks, rule conflicts, stale descriptions, and every rule vs trusted words.
   `ink_coverage.py`: printed rows no line covers (found the missing printer's line).
   `fit_broken.py`: scores a broken glyph against every checked occurrence of candidate letters + side-by-side image.
   Self-test (192 known glyphs, 24 letters): intact 100% (bal score), with 40% of one side erased 83% (rec score;
   use rec for broken letters). Only letters with checked rules can be tested: add rules first for the ones you need.
   Adding rules fast: `rule_candidates.py P ALL` (unruled clusters whose trusted words all contain a reading) →
   `candidate_sheet.py` (8 clusters per image, 16 typical + 4 most unusual each) → rule only clean rows → `audit.py`
   (rule vs trusted words; it caught ଲା vs ଲୋ). 2026-10-27: 48 candidates in 6 images, 39 ruled (some as ଣି, ପ୍ର, ର୍,
   ୍ୟ, not bare letters), 9 skipped as mixed; key coverage 40.1% → 51.8% of shapes.
   After adding rules ALWAYS rerun `fontkey_check.py` on settled + gold: each new rule is a new error check. 2026-10-27:
   8 flags → 3 wrong rules fixed (ୟ shares the ପୁ shape; a ପ and a ଷ୍ଠ were mis-filed), 2 tool faults (reph placed on
   the line above; fixed), 1 real misprint found (p03 L14 printed ସ୍ୱରୁପ).
   `reader_override.py`: spots where both readers agree but the final text differs (35 on 2026-10-27, mostly font-key
   conventions). A hit is a question, not an error: both readers can be wrong together (p13 L19: both read ଷ for a
   heavily inked ଶ). Settle every letter dispute with fit_broken scores against checked shapes, never by eye alone:
   on 2026-10-27 I changed gold to ଷଶୀ by eye and had to revert it when the scores said ଶ (0.98 vs 0.78–0.84).
7. `build_text.py` → text/…md.

## 2. OCR model
- Training lines: `build_pairs.py` (MINCONF=medium adds medium-confidence lines: they helped in all 3 seeds,
  ~10% vs ~14.5% test error). Hold out gold (test) and gold/dev.tsv (tuning) lines; NODEV=1 for the final model.
- Settings (all measured here): OMP_THREAD_LIMIT=2 (≥2.5× faster than default on 2 cores); learning rate 0.002 WITH
  --reset_learning_rate (without the reset the rate is ignored: models came out byte-identical); 3 distorted copies;
  800 steps for comparisons. Final-model length (3 seeds each, dev = choosing set): 1200 steps is as good as or better than 2400 on two
  training sets (174 lines: dev 12.0% vs 13.1%; 181 lines: 11.0% vs 12.9%; ranges overlap) at half the time, and
  adding today's 7 raised lines did not hurt (dev 12.0 -> 11.0 at 1200). final3's worse test score (9.9 vs final2 7.1)
  was one run each and is within the spread seen here (test 8.5–10.1), so it is not evidence against 1200.
  Use 1200. A final model trains on dev too, so it cannot be chosen by dev: pick settings first, train once, report.
  Change ONE thing per comparison (final3 changed length and 7 lines at once). Learning-rate and thread settings are pipeline.py defaults.
- `exp.sh` = one experiment → train/experiments.tsv (all settings + scores + model fingerprint).
- `compare.sh` = two options × 3 seeds, two at a time. Single runs move ~2 points by chance; do not decide on one run.
- `ft_prepare.py` caches training files (14× faster repeat preparation). `job.sh` runs jobs by name and reports
  INTERRUPTED if the workspace restarted. Long runs in the cloud workspace: start them with the tracked background-task tool, NOT job.sh/setsid (detached jobs
  are stopped a few minutes after a reply ends; a comparison was cut twice on 2026-10-27). Never find processes by command text (it matched itself three times: pkill -f kills the calling shell). Long runs:
  job.sh, or a background task stopped with the task tool.
- Decisions on small data: 17 dev lines were too few (answers kept coming out "probably"). Use `kfold.sh NAME POOL`
  (5 folds, every pool line scored once by a model that never saw it; folds run two at a time; resumable).
- Thread count does not change the trained model (1 vs 2 threads: byte-identical, 2026-10-27), so run two 1-thread
  trainings in parallel (~1.4x throughput).
- A single final-model run is not evidence: on 2026-10-27 final runs on slightly different data scored 7.8-12.8% on
  test with the same settings. Never replace a published model on one run; check the data change with kfold first.
- gold/dev.tsv holds its own copy of each tuning line: a transcription correction must go there too (audit check 7).
- Line images: check crop heights first. Tall crops (other lines, rules, blank space) read far worse (2026-10-27: 21
  of 200 crops >240 px: 32% vs 11% error). `trim_crop.py` cuts a crop to its own text band (largest ink band, never
  below 100 px). Cross-validated on the 4 healthy folds: 11.9% -> 8.8% (88 lines better / 50 worse). One extreme crop
  (34 x 2482 px, 6 characters) made a fold's model collapse while its training log looked normal: hence the 100-px
  floor and the kfold per-fold warning. Train and read the same way (cer.py --trim; TRIM=1 package_ocr.sh).
- Disk: each training run leaves ~500 MB of checkpoints; ~40 runs filled the 28 GB session allowance on 2026-10-27
  (writes failed mid-session). exp.sh and kfold now delete a run's working folder once its model is saved
  (KEEP_WORK=1 to keep it). Check `du -sh` of the project folder before long experiment series.
- Choose settings on dev; report on gold only. `package_ocr.sh MODEL` → dist/…tgz with README and scores.
- Point train/models/CURRENT.traineddata at the model in use.

## 3. Translation
- Layout and rules: TRANSLATE_BRIEF.md (final reader layout from the start; shared crops in sources/crops/ + INDEX.tsv).
- Drafts → independent reviews → fix agents → faithfulness audit (word-by-word table per line: omissions, additions,
  misreadings, too-literal, needless changes) → independent verifier → fixes. Each round still found real errors
  (7, 3, 5, then 57 accepted of 58), so plan for the audit + verify rounds.
- All reviewers here were one model family; that is a known weakness (shared blind spots). A different model or a
  fluent reader is the real independent check.
- `crosscheck_claims.py` (same source cited in two sections), `concordance.py` (all uses of a word, for book-wide notes),
  `check_translation.py` (coverage; stale [l]/[m] confidence marks after a line changes confidence), `corpus_search.py` (a word across
  every Odia text on disk, OCR-variant tolerant, --fuzzy; hits are OCR, label R; read the whole passage before glossing a quote), dictionary via `dictlookup.py` (Praharaj by word → leaf → page image).

## 4. Publishing to the Docs document
- Keep local mirror files of every published section; never edit the document without the same change in a mirror.
- Full drift check (the 8-phrase probe missed a stale mirror all day): export the doc to a blob (Docs create blob from
  the tab file, format markdown), download the asset with the Artifact tool's read+path (it goes to disk, not into the
  conversation), then `doc_drift.py P EXPORT.md`. Check (a) mirror paragraphs missing from the doc is exact (2026-10-27:
  609/610 matched; the 1 was a real unpushed fix). Check (b) unmirrored doc paragraphs is noisy for translation
  passages was fixed by matching against the joined mirror text; at rev 111 both checks are 0 (full sync).
- `prepare_doc_edit.sh FIXES.tsv OUT` (dry run → apply → lint → ops + drift probe), then send the probe search and the ops.
- Large sections: upload the markdown as an artifact asset → blob → replace blocks (inline content is capped at 32 KB).
- Replacements are sent as markdown (plain-text replacement spread italics over the new text). List numbers ("10. ")
  are not text in the doc; fixes_to_doc_ops.py strips them.
- Drift check: read with payload {"kind":"view","sinceRev":<last rev you wrote>}: only blocks changed since show.
  Search: payload {"kind":"search","pattern":"<regex>"}.
- After a note gains a new fact, reread the WHOLE note: a new fact can contradict an older sentence in it (n30 did).

## 5. Uploading a file (e.g. the OCR package) to the user's Google Drive
The Drive connector can't take a multi-MB binary from here (it would have to pass through the conversation as base64).
Route that worked (needs the desktop app linked and the user's permission for that folder):
1. SendUserFile the file → device_commit_files (fileUuid → Downloads; force=true to overwrite) → device_stage_files
   (gives /mnt/user-data/uploads/Downloads/<name>, which the browser upload accepts).
2. In Chrome, open the Drive folder; before clicking anything, patch `HTMLInputElement.prototype.click` so a file input
   is kept in the page instead of opening the native picker; New → File upload; find the `input type=file`; file_upload
   with the staged path; restore the original click.
3. Same name already there → Drive asks "Replace existing file / Keep both": Replace keeps the old one as a version.
4. Check with the Drive search tool that the size matches; close the tab.
- Tools added 2026-10-27 16:50: tools/kfold_cmp.py (compare two cross-validation runs: CER, better/worse, sign test); tools/archive_page.sh (fetch a printed page of an archive.org book by page number, offsets in tools/archive_offsets.tsv); fixes_to_doc_ops.py now emits the accepted payload shape and prints the exact update call. Drift check route: Claude_Docs__create object=blob engine=blob payload {"from":{"object":"file","id":"da87e5b0-ef28"},"format":"markdown"} -> Artifact read path=<asset> -> tools/doc_drift.py.
