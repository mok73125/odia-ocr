# Score methods against the gold set at line level.
# Metrics: CER (character error rate = edit distance / gold length), WER, and NORMALISATION hits
# (places where the method has a vowel/length or spelling that is "more standard" than the print:
#  approximated as substitutions among the pairs below — reported separately, not added to CER).
# Methods: any directory or file mapping (page, lineA) -> text:
#   readers A, B (line-numbered files); tesseract models (run live on the gold line crops);
#   paragraph witnesses (G, L, M) are aligned to each gold line by best window (approximate, marked ~).
# Also prints a character confusion table (top 20) per method -> which glyphs cause errors (feeds the font key).
# usage: python3 -I tools/cer.py P_DIR GOLD.tsv [--model NAME=path/to.traineddata ...]
import sys, os, re, difflib, unicodedata, subprocess, collections
P, GOLD = sys.argv[1], sys.argv[2]
models = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a and not a.startswith('--')) if False else {}
for i, a in enumerate(sys.argv):
    if a == '--model': n, p = sys.argv[i + 1].split('=', 1); models[n] = p
nfc = lambda s: unicodedata.normalize('NFC', ' '.join(s.split()))
def prim(s):
    s = re.sub(r'\{\?\?[^}]*\}', '⍰', s); return re.sub(r'\{\?([^|}]*)(\|[^}]*)?\}', r'\1', s)
def ed(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]
gold = {}
for r in open(GOLD, encoding='utf-8'):
    c = r.rstrip('\n').split('\t')
    if len(c) >= 3 and c[0].isdigit(): gold[(c[0].zfill(2), c[1])] = nfc(c[2])
linemap = {}
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); linemap[(pg, la)] = cr
def reader(w):
    out = {}
    for pg in sorted({k[0] for k in gold}):
        f = f'{P}/witness/{w}/p{pg}.txt'
        if not os.path.exists(f): continue
        t = open(f, encoding='utf-8').read().split('## Notes')[0]
        for m in re.finditer(r'^(L\d+)\s?(.*)$', t, flags=re.M): out[(pg, m.group(1))] = nfc(prim(m.group(2)))
    return out
def para(path_fmt):
    out = {}
    for (pg, la), g in gold.items():
        f = path_fmt.format(pg=pg)
        if not os.path.exists(f): continue
        t = open(f, encoding='utf-8').read().split('Image labels')[0]
        t = re.sub(r'^#.*$', '', t, flags=re.M).replace('\\', '')
        toks = nfc(t).split(); n = len(g.split()); best, bs = '', 0
        for L in (n - 1, n, n + 1):
            for i in range(max(1, len(toks) - L + 1)):
                c = ' '.join(toks[i:i + L]); r = difflib.SequenceMatcher(None, c, g, autojunk=False).ratio()
                if r > bs: best, bs = c, r
        out[(pg, la)] = best if bs >= 0.3 else ''
    return out
def tess(model_path):
    td = os.path.dirname(model_path); lang = os.path.basename(model_path).replace('.traineddata', '')
    out = {}
    for (pg, la) in gold:
        cr = linemap.get((pg, la))
        if not cr or list(linemap.values()).count(cr) > 1: continue   # crop shared by 2 reader lines: OCR output can't be split
        sys.path.insert(0, f'{P}/tools'); from ocr_cache import ocr_line
        img = f'{P}/lines_v2/{cr}.png'
        if TRIM:   # --trim: read the line trimmed to its own text band (tools/trim_crop.py), as a trimmed-trained model expects
            import cv2; from trim_crop import trim
            os.makedirs(f'{P}/lines_trim/v2', exist_ok=True); tp = f'{P}/lines_trim/v2/{cr}.png'
            if not os.path.exists(tp): cv2.imwrite(tp, trim(cv2.imread(img, 0)))
            img = tp
        t = ocr_line(img, model_path, f'{P}/train/ocr_cache')
        if POSTFIX: t = t.replace('||', '॥').replace('|', '।')
        out[(pg, la)] = nfc(t)
    return out
POSTFIX = '--postfix' in sys.argv; TRIM = '--trim' in sys.argv
methods = {'A (reader)': reader('A'), 'B (reader)': reader('B'),
           '~G Drive OCR': para(P + '/witness/G/AK1957_p{pg}.txt'), '~L Lens': para(P + '/witness/L/p{pg}.txt'),
           '~M Gemini': para(P + '/witness/M/p{pg}.txt'), '~IA archive.org OCR': para(P + '/witness/IA/p{pg}.txt')}
for n, p in models.items(): methods[n] = tess(p)
print(f'gold lines: {len(gold)}   (~ = paragraph witness aligned to lines approximately)')
print(f'{"method":22s} {"lines":>5s} {"CER%":>6s} {"WER%":>6s}')
conf = {}
for name, m in methods.items():
    E = N = WE = WN = k = 0; cc = collections.Counter()
    for key, g in gold.items():
        if key not in m or not m[key]: continue
        h = m[key]; k += 1; E += ed(g, h); N += len(g); WE += ed(g.split(), h.split()); WN += len(g.split())
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, g, h, autojunk=False).get_opcodes():
            if op != 'equal': cc[(g[i1:i2] or '∅', h[j1:j2] or '∅')] += 1
    if k: print(f'{name:22s} {k:5d} {100*E/N:6.1f} {100*WE/WN:6.1f}'); conf[name] = cc
print('\nTop confusions (gold → method):')
for name, cc in conf.items():
    print(f'  {name}: ' + '; '.join(f'{a}→{b}×{n}' for (a, b), n in cc.most_common(12)))
