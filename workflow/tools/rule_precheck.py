# Pre-check candidate shape rules against TRUSTED text before anyone looks at a sheet: for each (cluster, reading),
# count the trusted words the cluster occurs in (notes/fontkey/cluster_words.tsv) that contain the reading.
# CONSISTENT (all, >=3 words) -> quick sheet look; MIXED -> must split or reject; THIN (<3 words) -> needs sheet work.
# Not a ruling: word-level pairing can misplace a shape (see fontkey_words.py); only a sheet check rules.
# usage: python3 -I tools/rule_precheck.py P_DIR CANDIDATES.tsv
import sys, re, unicodedata
P, C = sys.argv[1], sys.argv[2]; nfc = lambda s: unicodedata.normalize('NFC', s)
ctx = {}
for l in open(f'{P}/notes/fontkey/cluster_words.tsv', encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if len(c) > 1: ctx[c[0]] = [(m.group(1), int(m.group(2) or 1)) for m in re.finditer(r'([^,×\s]+)(?:×(\d+))?', c[1])]
for l in open(C, encoding='utf-8'):
    if not l.strip() or l.startswith('#'): continue
    cl, rd = l.rstrip('\n').split('\t')[:2]; alts = [nfc(a) for a in rd.split('|')]
    ws = ctx.get(cl, []); n = sum(k for _, k in ws); ok = sum(k for w, k in ws if any(a in nfc(w) for a in alts))
    bad = [w for w, k in ws if not any(a in nfc(w) for a in alts)]
    v = 'NO TRUSTED CONTEXT' if n == 0 else 'THIN' if n < 3 and ok == n else 'CONSISTENT' if ok == n else 'MIXED'
    print(f'{cl}\t{rd}\t{v}\t{ok}/{n}' + (f'\tnot containing it: {", ".join(bad)}' if bad else ''))
