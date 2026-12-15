#!/bin/bash
# After agents write judge/out/*.tsv: ingest all (corrections re-applied), check, propose fixes, audit, report.
# usage: bash tools/round_done.sh            (then review the proposals; accepted ones go into judge/corrections.tsv)
cd "$(dirname "$0")/.."
P="$PWD"; mkdir -p "$P/tmp"
# Only batches not yet ingested (judge/out/.ingested lists them): re-ingesting old batches overwrote later by-hand
# fixes to settled rows (found 2026-10-27). ALL=1 re-ingests everything (corrections.tsv is still re-applied).
touch judge/out/.ingested
for f in judge/out/*.tsv; do [ -s "$f" ] || continue
  if [ -z "$ALL" ] && grep -qxF "$(basename $f)" judge/out/.ingested; then continue; fi
  # second-look files carry an extra agree/changed column: keep page, line, reading, confidence, evidence+verdict
  python3 -I -c "
import sys
for l in open('$f',encoding='utf-8'):
    c=l.rstrip('\n').split('\t')
    if len(c)>=4: print('\t'.join(c[:4]+[' | '.join(c[4:])]))" > "$P/tmp/_in.tsv"
  echo "== $(basename $f): $(python3 -I tools/judge_ingest.py . "$P/tmp/_in.tsv" | tail -1)"
  basename "$f" >> judge/out/.ingested
  grep -c "changed" "$f" | sed 's/^/   lines changed vs earlier reading: /'
done
echo "== line-level font check:"; python3 -I tools/fontkey_check.py . witness/J/settled.tsv | tail -5
echo "== word-level font check + proposed fixes:"; python3 -I tools/propose_fixes.py . witness/J/settled.tsv
echo "== confidence:"; cut -f4 witness/J/settled.tsv | sort | uniq -c
echo "== audit:"; python3 -I tools/audit.py . | grep -v '^    ' | tail -5
