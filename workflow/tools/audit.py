# Whole-pipeline consistency audit: catches the kind of silent bugs found tonight (label clashes, wrong line maps,
# leaks, rules that contradict each other). Prints PROBLEM lines; exit code 1 if any.
# usage: python3 -I tools/audit.py P_DIR
import sys, re, os, glob, collections, unicodedata, numpy as np
P = sys.argv[1]; nfc = lambda s: unicodedata.normalize('NFC', ' '.join(s.split())); probs = []
def bad(msg): probs.append(msg); print('PROBLEM:', msg)
lm = {}; crops = collections.defaultdict(list)
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); lm[(pg, la)] = cr; crops[cr].append(la)
    if not os.path.exists(f'{P}/lines_v2/{cr}.png'): bad(f'linemap {pg} {la} -> missing image {cr}')
    if float(s) < 0.3 and s != '0.00' and False: bad(f'linemap {pg} {la} -> {cr} has low similarity {s} (check by eye)')
shared = {cr: l for cr, l in crops.items() if len(l) > 1}
for (pg, la), cr in lm.items():
    s = next(r.split('\t')[3] for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:] if r.split('\t')[:2] == [pg, la])
    if float(s) < 0.3 and s != '0.00' and cr not in shared: bad(f'linemap {pg} {la} -> {cr} has low similarity {s} (check by eye)')
# 1. reader lines without a printed line
for f in glob.glob(f'{P}/witness/A/p*.txt'):
    pg = f[-6:-4]
    for m in re.finditer(r'^(L\d+)\s', open(f, encoding='utf-8').read().split('## Notes')[0], flags=re.M):
        if (pg, m.group(1)) not in lm and pg != '02': bad(f'reader line {pg} {m.group(1)} has no printed line in linemap')
# 2. trusted text per crop (gold + settled), and training pairs that disagree with it
trusted = {}
for l in open(f'{P}/gold/final.tsv', encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if (c[0], c[1]) in lm: trusted[lm[(c[0], c[1])]] = ('gold', nfc(c[2]))
for l in open(f'{P}/witness/J/settled.tsv', encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if (c[0], c[1]) in lm: trusted.setdefault(lm[(c[0], c[1])], ('settled', nfc(c[2])))
gold_crops = {cr for cr, (src, t) in trusted.items() if src == 'gold'}
for f in glob.glob(f'{P}/train/*_pairs.tsv'):
    # check only training sets built by tools/build_pairs.py (source lists like clean25 are filtered there)
    if 'aug' in os.path.basename(f) or 'all' in os.path.basename(f) or os.path.basename(f).startswith(('clean25', 'set1', 'settled', 'dry')): continue
    for l in open(f, encoding='utf-8'):
        c = l.rstrip('\n').split('\t')
        if len(c) < 3: continue
        cr = os.path.basename(c[1])[:-4]
        if not re.fullmatch(r'p\d\d-L\d+', cr): continue
        if cr in gold_crops: bad(f'{os.path.basename(f)}: GOLD crop {cr} used for training')
        if cr in shared: bad(f'{os.path.basename(f)}: crop {cr} holds 2 reader lines {shared[cr]} but is used as one training line')
        if cr in trusted and nfc(c[2]) != trusted[cr][1]:
            bad(f'{os.path.basename(f)}: {cr} text differs from {trusted[cr][0]} text:\n    train: {nfc(c[2])}\n    {trusted[cr][0]:5s}: {trusted[cr][1]}')
# 3. font rules: a cluster in two rules, or a rule cluster that no longer exists
seen = {}; cnt = np.bincount(np.load(f'{P}/notes/fontkey/blobs.npz')['cid'])
for r in open(f'{P}/notes/fontkey/rules.tsv', encoding='utf-8'):
    if r.startswith('#') or not r.strip(): continue
    cl, rd, *_ = r.rstrip('\n').split('\t')
    for x in cl.split(','):
        k = int(x.strip().lstrip('C'))
        if k in seen and seen[k] != rd: bad(f'cluster C{k} has two readings: {seen[k]} and {rd}')
        seen[k] = rd
        if k >= len(cnt) or cnt[k] == 0: bad(f'rule cluster C{k} ({rd}) has no members')
# 4. corrections that no longer apply
for r in open(f'{P}/judge/corrections.tsv', encoding='utf-8'):
    if r.startswith('#') or not r.strip(): continue
    pg, la, old, new, *_ = r.rstrip('\n').split('\t')
    t = next((nfc(l.split('\t')[2]) for l in open(f'{P}/witness/J/settled.tsv', encoding='utf-8') if l.split('\t')[:2] == [pg, la]), None)
    if t is None: bad(f'correction {pg} {la}: line not in settled.tsv')
    elif nfc(new).strip() not in t: bad(f'correction {pg} {la}: "{new.strip()}" not present in settled text')
# 5. settled rows whose description was overruled later in the same row (description may now be stale)
for l in open(f'{P}/witness/J/settled.tsv', encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if len(c) > 4 and '[later ruling' not in c[4] and re.search(r'\|\s*(changed|corrected):', c[4]) and re.search(r'\b(no|not)\b[^|]*(mark|printed)', c[4].split('|')[0]):
        print(f'CHECK: settled {c[0]} {c[1]}: description says something is not printed, but the row was later changed; reread the description')
# 6. every ruled shape vs the trusted words it occurs in (refreshes cluster_words first): a MIXED rule means either a
#    transcription error in a trusted line (e.g. ପବତ୍ର for printed ପବିତ୍ର) or a word-pairing slip; look at it.
import subprocess, tempfile
subprocess.run(['python3', '-I', f'{P}/tools/cluster_words.py', P], capture_output=True)
with tempfile.NamedTemporaryFile('w', suffix='.tsv', delete=False, encoding='utf-8') as tf:
    for r in open(f'{P}/notes/fontkey/rules.tsv', encoding='utf-8'):
        if r.startswith('#') or not r.strip(): continue
        cl, rd = r.split('\t')[:2]
        for x in cl.split(','): tf.write(f'{x.strip()}\t{rd}\n')
for l in subprocess.run(['python3', '-I', f'{P}/tools/rule_precheck.py', P, tf.name], capture_output=True, text=True).stdout.splitlines():
    if '\tMIXED\t' in l: print('CHECK: rule vs trusted words:', l)
# 7. gold/dev.tsv keeps its own copy of each tuning line's text: it must match the settled text (2026-10-27: a
#    correction to p04 L01 reached settled.tsv but not dev.tsv, so the final model trained on the old text)
_st = {}
for l in open(f'{P}/witness/J/settled.tsv', encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if len(c) > 2: _st[(c[0], c[1])] = nfc(c[2])
for l in open(f'{P}/gold/dev.tsv', encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if len(c) > 2 and (c[0], c[1]) in _st and nfc(c[2]) != _st[(c[0], c[1])]:
        probs.append(1); print(f'PROBLEM: dev.tsv p{c[0]} {c[1]} differs from settled text')
print(f'{len(probs)} problems')
sys.exit(1 if probs else 0)
