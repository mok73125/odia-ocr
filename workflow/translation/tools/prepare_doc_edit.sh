#!/bin/bash
# One command that prepares a batch of document edits the safe way (RULES.md, "Editing the published document"):
#  1. dry-run the fixes on the mirrors (stops if any fix is ambiguous or missing)
#  2. apply them to the mirrors (--write; .bak kept)
#  3. lint the mirrors for working remarks (report only)
#  4. build the docs ops payload(s) and a drift-probe search pattern
# Then: send the probe search (all phrases must be found) and the ops payload(s) to the document.
# usage: bash tools/prepare_doc_edit.sh FIXES.tsv OUT_PREFIX
set -e; cd "$(dirname "$0")/.."; F=$1; O=$2
M="translation/front_doc.md translation/method_doc.md translation/t1_doc_part1.md translation/t1_doc_notes1_16.md translation/t1_doc_part2.md translation/t2_clean.md translation/t3_clean.md translation/t4_clean.md translation/openq_all.md translation/notes_book.md"
echo "== 1. dry run"; python3 -I tools/apply_text_fixes.py $F || { echo "STOP: fix rows not unique/found"; exit 1; }
rm -f translation/*.md.new
echo "== 2. apply to mirrors"; python3 -I tools/apply_text_fixes.py $F --write | tail -1
echo "== 3. reader lint"; python3 -I tools/reader_lint.py $M | tail -6 || true
echo "== 4. ops + probe"; python3 -I tools/fixes_to_doc_ops.py $F $O; python3 -I tools/mirror_probe.py 1 $M | grep -v '^   ' > ${O}_probe.txt; cat ${O}_probe.txt
