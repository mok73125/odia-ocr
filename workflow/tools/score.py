# Score machine witnesses against the words where both blind readers (A, B) agree.
# Truth set = word sequence alignment of A and B, keeping only words both have identically
# (primary reading of any {?X|Y} mark; words still carrying '?' are dropped).
# For each machine text, align its words to the reader sequence and count how many truth words it reproduces exactly.
# usage: python3 -I tools/score.py P_DIR page [page...]
import sys, re, os, difflib, unicodedata
P = sys.argv[1]; pages = sys.argv[2:]
nfc = lambda s: unicodedata.normalize('NFC', s)
def prim(s):
    s = re.sub(r'\{\?\?[^}]*\}', '?', s)
    return re.sub(r'\{\?([^|}]*)(\|[^}]*)?\}', r'\1', s)
def words_of(text):
    text = re.sub(r'[।॥|!,.\-\\]+', ' ', nfc(text))
    return [w for w in text.split() if re.search(r'[଀-୿]', w)]
def reader(w, pg):
    t = open(f'{P}/witness/{w}/p{pg}.txt', encoding='utf-8').read().split('## Notes')[0]
    lines = [prim(m.group(1)) for m in re.finditer(r'^L\d+\s?(.*)$', t, flags=re.M)]
    return words_of(' '.join(lines))
def mach(path):
    if not os.path.exists(path): return None
    t = open(path, encoding='utf-8').read().split('Image labels')[0]
    t = re.sub(r'^#.*$', '', t, flags=re.M)
    return words_of(t)
tot = {}
for pg in pages:
    a, b = reader('A', pg), reader('B', pg)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    truth = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal': truth += [w for w in a[i1:i2] if '?' not in w]
    srcs = {'G (Drive OCR)': f'{P}/witness/G/AK1957_p{pg}.txt', 'L (Lens)': f'{P}/witness/L/p{pg}.txt',
            'M (Gemini)': f'{P}/witness/M/p{pg}.txt', 'T (Tesseract)': f'{P}/witness/ocr/p{pg}.txt'}
    print(f'page {pg}: {len(truth)} truth words (A=B)')
    for name, path in srcs.items():
        m = mach(path)
        if m is None: continue
        s2 = difflib.SequenceMatcher(None, truth, m, autojunk=False)
        hit = sum(bl.size for bl in s2.get_matching_blocks())
        tot.setdefault(name, [0, 0]); tot[name][0] += hit; tot[name][1] += len(truth)
        print(f'   {name:15s} {hit:4d}/{len(truth)} = {100*hit/len(truth):5.1f}%')
print('TOTAL')
for name, (h, n) in tot.items(): print(f'   {name:15s} {h}/{n} = {100*h/n:.1f}%')
