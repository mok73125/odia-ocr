# Experiment: can a machine vote replace a human judge? For each test line, candidates = A, B (after auto-settling,
# first alternatives), our OCR, Drive, Lens (from packets). Pick: fewest font-check under-spellings, then the candidate
# closest to all others (median string). Score CER of the pick vs the gold, against A alone / B alone / an oracle.
import re, glob, collections, unicodedata, numpy as np, difflib
P = '.'; nfc = lambda s: unicodedata.normalize('NFC', ' '.join(s.split()))
plain = lambda s: re.sub(r'\{\?([^|}]*)[^}]*\}', r'\1', re.sub(r'\{\?\?[^}]*\}', '⍰', s))
d = np.load(f'{P}/notes/fontkey/blobs.npz'); meta, cid = d['meta'], d['cid']
src = open(f'{P}/tools/fontkey_check.py', encoding='utf-8').read(); ns = {'P': P, 'np': np}
exec(src[src.index('bounds_cache = {}'):src.index('flags = 0')], ns); bounds = ns['bounds']
rules = []
for r in open(f'{P}/notes/fontkey/rules.tsv', encoding='utf-8'):
    if r.startswith('#') or not r.strip(): continue
    cl, rd, *_ = r.rstrip('\n').split('\t'); rules.append(({int(c.strip().lstrip('C')) for c in cl.split(',')}, unicodedata.normalize('NFC', rd)))
lm = {}
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); lm[(pg, la)] = int(cr.split('-L')[1])
def ed(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]
gold = {(r.split('\t')[0], r.split('\t')[1]): nfc(r.split('\t')[2]) for r in open('gold/final.tsv', encoding='utf-8')}
E = collections.Counter(); N = 0
for (pg, la), g in gold.items():
    try: md = open(f'packets/p{pg}-{la}.md', encoding='utf-8').read()
    except FileNotFoundError: continue
    if 'shares the printed line' in md: continue
    get = lambda lab: nfc(plain(re.search(rf'^{re.escape(lab)}.*?: (.*)$', md, flags=re.M).group(1)))
    C = {'A': get('A (auto-settled)'), 'B': get('B (auto-settled)'), 'ocr': get('our OCR'), 'drive': get('Drive OCR'), 'lens': get('Google Lens')}
    C = {k: v for k, v in C.items() if v and v != '(no match)'}
    ya, yb = bounds(int(pg))[lm[(pg, la)] - 1]
    ids = collections.Counter(int(cid[i]) for i, m in enumerate(meta) if m[0] == int(pg) and ya <= m[2] + m[4] / 2 <= yb)
    under = lambda t: sum(max(0, sum(ids[k] for k in cl) - sum(t.count(a) for a in rd.split('|'))) for cl, rd in rules)
    med = lambda k: sum(ed(C[k], C[j]) for j in C if j != k)
    pick = min(C, key=lambda k: (under(C[k]), med(k)))
    N += len(g)
    for k in ('A', 'B'): E[k] += ed(C.get(k, ''), g)
    E['vote'] += ed(C[pick], g); E['oracle (best candidate)'] += min(ed(v, g) for v in C.values())
for k, v in E.items(): print(f'{k:26s} CER {100 * v / N:5.1f}%')
