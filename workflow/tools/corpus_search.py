# Search every Odia text on disk for a word, tolerant of OCR spelling scatter, with context and source line numbers.
# Written 2026-10-27 for testing translation choices against how Jagannatha Dasa's circle used a word.
# Folding (always): nukta letters = plain (ଡ଼=ଡ, ଢ଼=ଢ), ୟ=ଯ, ଳ=ଲ, ଣ=ନ, ଶ=ଷ=ସ is NOT folded (meaningful).
# --fuzzy also accepts one inserted/deleted/changed character in words of 4+ letters.
# Everything found here is OCR text: label it R unless checked on the page image.
# usage: python3 -I tools/corpus_search.py P_DIR WORD [WORD ...] [--fuzzy] [--max 15] [--ctx 2]
# Before glossing a quote, read its whole passage (--ctx 6 on that line): who does what to whom is often a line away.
import sys, re, glob, os, unicodedata, collections
a = sys.argv[1:]; P = a.pop(0)
FUZZY = '--fuzzy' in a; a = [x for x in a if x != '--fuzzy']
def opt(name, d):
    if name in a: i = a.index(name); v = int(a[i + 1]); del a[i:i + 2]; return v
    return d
MAX, CTX = opt('--max', 15), opt('--ctx', 2)   # ctx 2: one line either side was too little (a gloss was misread, 2026-10-27)
words = [unicodedata.normalize('NFC', w) for w in a]
FOLD = str.maketrans({'ୟ': 'ଯ', 'ଳ': 'ଲ', 'ଣ': 'ନ', '଼': None})
fold = lambda s: unicodedata.normalize('NFD', s).translate(FOLD)
def near(w, t):  # edit distance <= 1
    if abs(len(w) - len(t)) > 1: return False
    if len(w) == len(t): return sum(x != y for x, y in zip(w, t)) <= 1
    if len(w) > len(t): w, t = t, w
    return any(t[:i] + t[i + 1:] == w for i in range(len(t)))
SRC = sorted(set(glob.glob(f'{P}/papers/*.txt') + glob.glob(f'{P}/papers/context/*.txt') + glob.glob(f'{P}/papers/editions/*.txt')))
for w in words:
    fw = fold(w); hits = collections.defaultdict(list)
    for f in SRC:
        L = open(f, encoding='utf-8', errors='replace').read().split('\n')
        for i, l in enumerate(L):
            fl = fold(l)
            ok = fw in fl
            if not ok and FUZZY and len(fw) >= 4:
                ok = any(near(fw, t) for t in re.findall(r'[଀-୿̀-ͯ]+', fl) if abs(len(t) - len(fw)) <= 1)
            if ok: hits[f].append(i)
    total = sum(len(v) for v in hits.values())
    print(f'=== {w}: {total} lines in {len(hits)} sources' + (' (fuzzy)' if FUZZY else ''))
    for f, ids in sorted(hits.items(), key=lambda x: -len(x[1])):
        print(f'  {os.path.basename(f)}: {len(ids)}')
    shown = 0
    for f, ids in sorted(hits.items(), key=lambda x: -len(x[1])):
        L = open(f, encoding='utf-8', errors='replace').read().split('\n')
        for i in ids:
            if shown >= MAX: break
            ctx = ' / '.join(x.strip() for x in L[max(0, i - CTX):i + CTX + 1] if x.strip())
            print(f'    [{os.path.basename(f)[:28]} l.{i + 1}] {ctx[:220]}'); shown += 1
