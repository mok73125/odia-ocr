# Where did the final text override BOTH independent readers? For every line, aligns the words of reader A, reader B
# and the final text (gold/final.tsv, else witness/J/settled.tsv) and lists each spot where A and B agree on a
# confident word (no {?..} mark) but the final text has something else. Each hit is either a deliberate, documented
# ruling (see settled descriptions / judge/corrections.tsv) or a silent normalisation error. Written 2026-10-27 after
# p13 L19: both readers had ଷଶୀ, gold had normalised it to ଶଶୀ.
# usage: python3 -I tools/reader_override.py P_DIR [--all]   (--all also lists hits already explained in corrections.tsv)
import sys, re, glob, difflib, unicodedata
P = sys.argv[1]; ALL = '--all' in sys.argv
nfc = lambda s: unicodedata.normalize('NFC', s)
def reader(w):
    out = {}
    for f in glob.glob(f'{P}/witness/{w}/p*.txt'):
        pg = re.search(r'p(\d\d)', f).group(1)
        for l in open(f, encoding='utf-8'):
            m = re.match(r'(L\d+)\s+(.*)', l.strip())
            if m: out[(pg, m.group(1))] = nfc(m.group(2))
    return out
A, B = reader('A'), reader('B')
final = {}
for src in (f'{P}/witness/J/settled.tsv', f'{P}/gold/final.tsv'):   # gold last: it wins
    for l in open(src, encoding='utf-8'):
        c = l.rstrip('\n').split('\t')
        if len(c) > 2 and c[0].isdigit(): final[(c[0], c[1])] = (nfc(c[2]), src.split('/')[-2])
explained = open(f'{P}/judge/corrections.tsv', encoding='utf-8').read()
toks = lambda s: [t for t in re.split(r'\s+', re.sub(r'[।॥|,;:]', ' ', s)) if t]
def pairs(x, y):  # word alignment by sequence matching; returns {index_in_x: word_in_y} for 1:1 replaced/equal words
    sm = difflib.SequenceMatcher(None, x, y, autojunk=False); out = {}
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op in ('equal', 'replace') and i2 - i1 == j2 - j1:
            for k in range(i2 - i1): out[i1 + k] = y[j1 + k]
    return out
hits = 0
for key in sorted(final):
    if key not in A or key not in B: continue
    f, src = final[key]; ta, tb, tf = toks(A[key]), toks(B[key]), toks(f)
    ab, af = pairs(ta, tb), pairs(ta, tf)
    for i, wa in enumerate(ta):
        if '{' in wa or '}' in wa or '?' in wa: continue
        wb, wf = ab.get(i), af.get(i)
        if wb is None or wf is None or wa != wb or wa == wf: continue
        if not ALL and (wf in explained and wa in explained): continue
        hits += 1; print(f'p{key[0]} {key[1]}\t{src}\tA=B: {wa}\tfinal: {wf}')
print(f'{hits} spots where both readers agree and the final text differs' + ('' if ALL else ' (explained corrections hidden)'))
