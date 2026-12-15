# Does shape-key post-correction (propose_fixes.py, top proposal per flagged word) help? Measured on a kfold run's
# held-out readings (train/kfold_NAME.tsv: every line read by a model that never saw it), so ~190 lines, not 17.
# usage: python3 -I tools/postfix_kfold.py P_DIR NAME
import sys, re, subprocess, tempfile, collections, unicodedata
P, N = sys.argv[1], sys.argv[2]; nfc = lambda s: unicodedata.normalize('NFC', ' '.join(s.split()))
def lev(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]
inv = collections.defaultdict(list)
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); inv[cr].append((pg, la))
rows, ref = [], {}
for l in open(f'{P}/train/kfold_{N}.tsv', encoding='utf-8'):
    name, k, e, n, hyp, gold = l.rstrip('\n').split('\t')
    m = re.match(r'tr_p(\d\d)_L(\d+)', name); cr = f'p{m.group(1)}-L{m.group(2)}'
    if len(inv.get(cr, [])) != 1: continue          # crop shared by two reader lines: skip
    key = inv[cr][0]; rows.append((key[0], key[1], nfc(hyp))); ref[key] = nfc(gold)
with tempfile.NamedTemporaryFile('w', suffix='.tsv', delete=False, encoding='utf-8') as f:
    f.writelines('\t'.join(r) + '\n' for r in rows); fn = f.name
out = subprocess.run(['python3', '-I', f'{P}/tools/propose_fixes.py', P, fn], capture_output=True, text=True).stdout
fixed = {(r[0], r[1]): r[2] for r in rows}
for l in out.splitlines():
    m = re.match(r'p(\d\d) (L\d+): "([^"]*)" \(missing printed "[^"]*"\) -> (.*)', l)
    if not m or 'no single edit' in m.group(4): continue
    k = (m.group(1), m.group(2))
    if k in fixed: fixed[k] = fixed[k].replace(m.group(3), m.group(4).split(' | ')[0], 1)
E0 = sum(lev(r[2], ref[(r[0], r[1])]) for r in rows); E1 = sum(lev(fixed[(r[0], r[1])], ref[(r[0], r[1])]) for r in rows)
C = sum(len(ref[(r[0], r[1])]) for r in rows)
better = sum(lev(fixed[(r[0], r[1])], ref[(r[0], r[1])]) < lev(r[2], ref[(r[0], r[1])]) for r in rows)
worse = sum(lev(fixed[(r[0], r[1])], ref[(r[0], r[1])]) > lev(r[2], ref[(r[0], r[1])]) for r in rows)
print(f'{N}: {len(rows)} held-out lines; CER {100 * E0 / C:.2f}% -> {100 * E1 / C:.2f}% with post-correction; lines better {better}, worse {worse}')
