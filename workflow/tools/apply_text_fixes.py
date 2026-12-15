# Apply checked wording fixes to the published section files in one go, and report every fix that could not be
# placed (so nothing is silently skipped). Input: a TSV with columns file, old, new, why (one exact-text replacement
# per row; 'old' must occur exactly once in the file). Writes <file>.new and a diff summary; originals untouched until
# --write is given (then <file>.bak keeps the old version).
# usage: python3 -I tools/apply_text_fixes.py FIXES.tsv [--write]
import sys, os, difflib, collections
FIX, WRITE = sys.argv[1], '--write' in sys.argv
rows = [l.rstrip('\n').split('\t') for l in open(FIX, encoding='utf-8') if l.strip() and not l.startswith('#')]
byfile = collections.defaultdict(list)
for r in rows:
    if r[0] == 'file': continue
    byfile[r[0]].append(r)
bad = 0
for f, rs in byfile.items():
    t = open(f, encoding='utf-8').read(); orig = t
    for r in rs:
        old, new = r[1], r[2]; n = t.count(old)
        if n != 1: bad += 1; print(f'NOT APPLIED ({n} matches) {os.path.basename(f)}: {old[:70]!r}'); continue
        t = t.replace(old, new, 1)
    changed = sum(1 for d in difflib.ndiff(orig.splitlines(), t.splitlines()) if d.startswith('+ '))
    print(f'{os.path.basename(f)}: {len(rs)} fixes, {changed} lines changed')
    open(f + '.new', 'w', encoding='utf-8').write(t)
    if WRITE: os.replace(f, f + '.bak'); os.replace(f + '.new', f)
print(f'{bad} fixes not applied')
sys.exit(1 if bad else 0)
