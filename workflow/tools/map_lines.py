# Map reader A's line numbers to line-crop images (lines_v2/pNN-LMM.png), since crop numbering can be off
# (headers, merged/split lines). Tesseract-reads each crop, then aligns crops to A's lines monotonically
# by character similarity (dynamic programming). Writes notes/linemap.tsv: page, lineA, crop, similarity.
# usage: python3 -I tools/map_lines.py P_DIR [pages...]
import sys, os, re, glob, subprocess, difflib, unicodedata
import glob as _g, re as _re
def _pages(P): return sorted(int(_re.search(r'p-(\d+)\.png', f).group(1)) for f in _g.glob(f'{P}/src/pages/p-*.png'))  # every page image present
P = sys.argv[1]; pages = sys.argv[2:] or [f'{n:02d}' for n in _pages(P)]
nfc = lambda s: unicodedata.normalize('NFC', s)
def prim(s):
    s = re.sub(r'\{\?\?[^}]*\}', '?', s); return re.sub(r'\{\?([^|}]*)(\|[^}]*)?\}', r'\1', s)
def ocr(img):
    r = subprocess.run([os.environ.get('TESSERACT', 'tesseract'), img, '-', '--psm', '7', '--tessdata-dir', f'{P}/tools/tessdata', '-l', 'ori'],
                       capture_output=True, text=True)
    return nfc(r.stdout.strip())
rows = []
for pg in pages:
    t = open(f'{P}/witness/A/p{pg}.txt', encoding='utf-8').read().split('## Notes')[0]
    A = [(m.group(1), nfc(prim(m.group(2)))) for m in re.finditer(r'^(L\d+)\s?(.*)$', t, flags=re.M)]
    crops = sorted(glob.glob(f'{P}/lines_v2/p{pg}-L*.png'))
    C = [(os.path.basename(c)[:-4], ocr(c)) for c in crops]
    sim = lambda a, c: difflib.SequenceMatcher(None, a, c, autojunk=False).ratio()
    n, m = len(A), len(C)
    # DP: match A lines to crops in order, allowing skipped crops (headers) and skipped A lines
    INF = -1e9; best = [[INF] * (m + 1) for _ in range(n + 1)]; back = {}
    best[0] = [0.0] * (m + 1)
    for i in range(1, n + 1):
        for j in range(0, m + 1):
            cands = []
            if j > 0: cands.append((best[i - 1][j - 1] + sim(A[i - 1][1], C[j - 1][1]), (i - 1, j - 1, 'm')))
            cands.append((best[i - 1][j] - 0.3, (i - 1, j, 'skipA')))
            if j > 0: cands.append((best[i][j - 1] - 0.05, (i, j - 1, 'skipC')))
            v, b = max(cands, key=lambda x: x[0]); best[i][j] = v; back[(i, j)] = b
    i, j = n, max(range(m + 1), key=lambda jj: best[n][jj]); out = []
    while i > 0:
        pi, pj, op = back[(i, j)]
        if op == 'm': out.append((A[i - 1][0], C[j - 1][0], sim(A[i - 1][1], C[j - 1][1])))
        i, j = pi, pj
    for la, cr, s in reversed(out): rows.append(f'{pg}\t{la}\t{cr}\t{s:.2f}')
    print(pg, len(A), 'A lines', len(C), 'crops', len(out), 'matched; low-sim', sum(1 for *_, s in out if s < 0.3))
# Keep the rows of pages NOT given on the command line (this used to overwrite the whole file with only the given pages)
_f = f'{P}/notes/linemap.tsv'; _done = {r.split('\t')[0] for r in rows}
_old = [r for r in (open(_f, encoding='utf-8').read().splitlines()[1:] if os.path.exists(_f) else []) if r.split('\t')[0] not in _done]
_all = sorted(_old + rows, key=lambda r: (r.split('\t')[0], r.split('\t')[1]))
open(_f, 'w', encoding='utf-8').write('page\tlineA\tcrop\tsim\n' + '\n'.join(_all) + '\n')
