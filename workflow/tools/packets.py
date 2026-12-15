# Evidence packets: one folder entry per reader line, so a checker looks only at the OPEN spots.
# For each line (page, reader line):  packets/pNN-LMM.png  = printed line, shapes labelled by cluster, VERIFIED readings
# written under each shape (unverified shapes show "?Cn");  packets/pNN-LMM.md = all witnesses aligned:
#   A and B after auto-settling (tools/auto_resolve.py output witness/Ar, witness/Br), our OCR (model given),
#   Drive / Lens / archive.org (best-matching window of the page text), 1973 hint per open doubt,
#   font-check flags for the agreed reading, and a STATUS: AGREED-CLEAN / AGREED-FLAGGED / OPEN (n spots).
# Also writes packets/INDEX.tsv (one row per line, status, n open spots) for triage.
# usage: python3 -I tools/packets.py P_DIR MODEL.traineddata [pages...]
import sys, os, re, glob, difflib, subprocess, collections, unicodedata, numpy as np, cv2
# MODEL may be omitted (or '-'): then train/models/CURRENT.traineddata, a link to the model in use (set 2026-10-27).
P = sys.argv[1]; MODEL = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else f'{P}/train/models/CURRENT.traineddata'
import glob as _g, re as _re
def _pages(P): return sorted(int(_re.search(r'p-(\d+)\.png', f).group(1)) for f in _g.glob(f'{P}/src/pages/p-*.png'))  # every page image present
pages = sys.argv[3:] or [f'{n:02d}' for n in _pages(P)]
OUT = f'{P}/packets'; os.makedirs(OUT, exist_ok=True)
nfc = lambda s: unicodedata.normalize('NFC', ' '.join(s.split()))
MARK = re.compile(r'\{\?([^}]*)\}')
plain = lambda s: MARK.sub(lambda m: m.group(1).split('|')[0], re.sub(r'\{\?\?[^}]*\}', '⍰', s))
d = np.load(f'{P}/notes/fontkey/blobs.npz'); meta, cid = d['meta'], d['cid']
src = open(f'{P}/tools/fontkey_check.py', encoding='utf-8').read()
ns = {'P': P, 'np': np}; exec(src[src.index('bounds_cache = {}'):src.index('flags = 0')], ns); bounds = ns['bounds']
rules, rule_of = [], {}
for r in open(f'{P}/notes/fontkey/rules.tsv', encoding='utf-8'):
    if r.startswith('#') or not r.strip(): continue
    cl, rd, *_ = r.rstrip('\n').split('\t'); ids = {int(c.strip().lstrip('C')) for c in cl.split(',')}
    rules.append((ids, unicodedata.normalize('NFC', rd)))
    for i in ids: rule_of[i] = unicodedata.normalize('NFC', rd)
for i in (0, 1, 2): rule_of.setdefault(i, 'bar: ା or ।')  # verified bar sort; display only, not counted
linemap = {}; bycrop = collections.defaultdict(list)
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); linemap[(pg, la)] = cr; bycrop[(pg, cr)].append(la)
def lines_of(path):
    if not os.path.exists(path): return {}
    t = open(path, encoding='utf-8').read().split('## Notes')[0]
    return {m.group(1): m.group(2).strip() for m in re.finditer(r'^(L\d+)\s?(.*)$', t, flags=re.M)}
def window(path, ref):
    if not os.path.exists(path) or not ref: return ''
    t = open(path, encoding='utf-8').read().split('Image labels')[0]
    toks = nfc(re.sub(r'^#.*$', '', t, flags=re.M).replace('\\', '')).split(); n = len(ref.split()); best, bs = '', 0
    for L in (n - 1, n, n + 1):
        for i in range(max(1, len(toks) - L + 1)):
            c = ' '.join(toks[i:i + L]); r = difflib.SequenceMatcher(None, c, ref, autojunk=False).ratio()
            if r > bs: best, bs = c, r
    return best if bs >= 0.3 else '(no match)'
T73 = collections.Counter()
for f in glob.glob(f'{P}/witness/G/AK1973_p*.txt'): T73.update(re.findall(r'[଀-୿]+', nfc(open(f, encoding='utf-8').read())))
def hint73(tok):
    out = []
    for m in MARK.finditer(tok):
        alts = m.group(1).split('|')
        if len(alts) < 2 or alts[0].startswith('?'): continue
        cands = [re.sub(r'[^଀-୿]', '', plain(tok[:m.start()] + a + tok[m.end():])) for a in alts]
        hits = [c for c in cands if T73[c]]
        out.append(f'{{?{m.group(1)}}}: 1973 has ' + (', '.join(hits) if hits else 'none of these'))
    return out
sys.path.insert(0, f'{P}/tools'); from ocr_cache import ocr_line
def ocr(img):
    t = ocr_line(img, MODEL, f'{P}/train/ocr_cache')
    return nfc(t.replace('||', '॥').replace('|', '।'))
def labelled(pg, cr, path):
    cn = int(cr.split('-L')[1]); ya, yb = bounds(int(pg))[cn - 1]
    im = cv2.imread(f'{P}/src/pages/p-{pg}.png', cv2.IMREAD_GRAYSCALE)
    sel = sorted([(meta[i][1], i) for i in range(len(meta)) if meta[i][0] == int(pg) and ya <= meta[i][2] + meta[i][4] / 2 <= yb])
    if not sel: return
    x0 = max(0, min(meta[i][1] for _, i in sel) - 10); x1 = max(meta[i][1] + meta[i][3] for _, i in sel) + 10
    crop = cv2.cvtColor(im[max(0, ya - 10):yb + 10, x0:x1], cv2.COLOR_GRAY2BGR); S = 2
    crop = cv2.resize(crop, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    band = np.full((70, crop.shape[1], 3), 255, np.uint8)
    for j, (x, i) in enumerate(sel):
        c = int(cid[i]); ok = c in rule_of; col = (0, 140, 0) if ok else (0, 0, 220)
        bx, by, bw, bh = meta[i][1] - x0, meta[i][2] - max(0, ya - 10), meta[i][3], meta[i][4]
        cv2.rectangle(crop, (S * bx, S * by), (S * (bx + bw), S * (by + bh)), col, 1)
        cv2.putText(band, ('' if ok else '?') + f'C{c}', (S * bx, 18 + 22 * (j % 3)), cv2.FONT_HERSHEY_SIMPLEX, 0.42, col, 1)
    cv2.imwrite(path, np.vstack([band, crop]))
    # close-ups: the plain line in 3 overlapping parts at 4x, so a checker needs no zoom tool
    raw = im[max(0, ya - 10):yb + 10, x0:x1]; w = raw.shape[1]
    for k in range(3):
        a, b = max(0, int(w * k / 3) - 40), min(w, int(w * (k + 1) / 3) + 40)
        cv2.imwrite(path.replace('.png', f'_z{k + 1}.png'), cv2.resize(raw[:, a:b], None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC))
def flags_for(pg, cr, text):
    cn = int(cr.split('-L')[1]); ya, yb = bounds(int(pg))[cn - 1]
    ids = collections.Counter(int(cid[i]) for i, m in enumerate(meta) if m[0] == int(pg) and ya <= m[2] + m[4] / 2 <= yb)
    out = []
    for cl, rd in rules:
        pr = sum(ids[k] for k in cl); sp = sum(text.count(a) for a in rd.split('|'))
        if sp < pr: out.append(f'print has {pr}× "{rd}", text spells {sp}×')
    return out
def word_flags(pg, cr, text):  # word-by-word check (see tools/fontkey_words.py); [] if words can't be paired
    cn = int(cr.split('-L')[1]); ya, yb = bounds(int(pg))[cn - 1]
    L = sorted([i for i, m in enumerate(meta) if m[0] == int(pg) and ya <= m[2] + m[4] / 2 <= yb], key=lambda i: meta[i][1])
    toks = [t.strip('।॥|-') for t in text.split() if t not in ('।', '॥', '|', '||', '-')]; toks = [t for t in toks if t]
    def split(gap):
        words, w, right = [], [L[0]], meta[L[0]][1] + meta[L[0]][3]
        for b in L[1:]:
            if meta[b][1] - right > gap: words.append(w); w = [b]
            else: w.append(b)
            right = max(right, meta[b][1] + meta[b][3])
        words.append(w)
        return [w for w in words if not all(int(cid[i]) in (0, 1, 2) for i in w)]
    if not L: return []
    words = next((ws for g in (12, 10, 14, 16, 8, 18, 20, 22) for ws in [split(g)] if len(ws) == len(toks)), None)
    if words is None: return []
    out = []
    for k, (w, t) in enumerate(zip(words, toks)):
        ids = collections.Counter(int(cid[i]) for i in w)
        for cl, rd in rules:
            pr = sum(ids[x] for x in cl); sp = sum(t.count(a) for a in rd.split('|'))
            nb = ' '.join(toks[max(0, k - 1):k] + toks[k + 1:k + 2])
            if sp < pr and not any(a in nb for a in rd.split('|')): out.append(f'word {k + 1} "{t}": printed sort "{rd}" missing')
    return out
CW = {}
try:
    for l in open(f'{P}/notes/fontkey/cluster_words.tsv', encoding='utf-8'):
        k, v = l.rstrip('\n').split('\t'); CW[int(k[1:])] = v
except FileNotFoundError: pass
def unverified_here(pg, cr):
    cn = int(cr.split('-L')[1]); ya, yb = bounds(int(pg))[cn - 1]
    cs = sorted({int(cid[i]) for i, m in enumerate(meta) if m[0] == int(pg) and ya <= m[2] + m[4] / 2 <= yb} - set(rule_of))
    return [f'?C{c}: ' + (CW[c] if c in CW else '(no trusted context yet)') for c in cs]
index = []
for pg in pages:
    A, B = lines_of(f'{P}/witness/Ar/p{pg}.txt'), lines_of(f'{P}/witness/Br/p{pg}.txt')
    for la, a in A.items():
        cr = linemap.get((pg, la))
        if not cr: continue
        b = B.get(la, ''); sib = [l for l in bycrop[(pg, cr)] if l != la]
        img = f'{OUT}/p{pg}-{la}.png'; labelled(pg, cr, img)
        ref = plain(a); oc = ocr(f'{P}/lines_v2/{cr}.png')
        agree = nfc(plain(a)) == nfc(plain(b)) and '{' not in a + b
        open_spots = [t for t in nfc(a).split() if '{' in t] + [t for t in nfc(b).split() if '{' in t]
        if agree:
            fl = flags_for(pg, cr, ' '.join([nfc(plain(a))] + [nfc(plain(A.get(l, ''))) for l in sib]))
            if not sib: fl = word_flags(pg, cr, nfc(plain(a))) or fl
            status = 'AGREED-FLAGGED' if fl else 'AGREED-CLEAN'
        else:
            fl = []; diff = sum(1 for o in difflib.SequenceMatcher(None, nfc(plain(a)).split(), nfc(plain(b)).split()).get_opcodes() if o[0] != 'equal')
            status = f'OPEN ({len(open_spots)} doubt marks, {diff} A/B word differences)'
        md = [f'# p{pg} {la}  (printed line {cr}{"; shares the printed line with " + ", ".join(sib) if sib else ""})', f'STATUS: {status}', '',
              f'Image: {os.path.basename(img)}  (green box = verified shape, label = cluster; red ?Cn = unverified); close-ups 4x: ' + ', '.join(os.path.basename(img).replace('.png', f'_z{k}.png') for k in (1, 2, 3)), '',
              f'A (auto-settled): {a}', f'B (auto-settled): {b}', f'our OCR ({os.path.basename(MODEL)}): {oc}',
              f'Drive OCR:   {window(f"{P}/witness/G/AK1957_p{pg}.txt", ref)}', f'Google Lens: {window(f"{P}/witness/L/p{pg}.txt", ref)}',
              f'archive.org: {window(f"{P}/witness/IA/p{pg}.txt", ref)}', '']
        h = [x for t in set(open_spots) for x in hint73(t)]
        if h: md += ['1973 edition hints (right 31/36 on test lines; edited text, may modernise spelling):'] + [f'- {x}' for x in sorted(h)] + ['']
        if not agree:
            for nm, t in (('A', a), ('B', b)):
                f2 = flags_for(pg, cr, ' '.join([nfc(plain(t))] + [nfc(plain(A.get(l, ''))) for l in sib]))
                if not sib: f2 = word_flags(pg, cr, nfc(plain(t))) or f2
                if f2: md += [f'FONT-CHECK FLAGS on {nm} (first alternatives): a verified printed sort is missing:'] + [f'- {x}' for x in f2] + ['']
        if fl: md += ['FONT-CHECK FLAGS on the agreed reading (a verified printed sort is missing from the text):'] + [f'- {x}' for x in fl] + ['']
        uv = unverified_here(pg, cr)
        if uv: md += ['Unverified shapes on this line and words each occurs in elsewhere (trusted text only):'] + [f'- {x}' for x in uv] + ['']
        open(f'{OUT}/p{pg}-{la}.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n')
        index.append((pg, la, cr, status.split(' (')[0], len(open_spots)))
with open(f'{OUT}/INDEX.tsv', 'w', encoding='utf-8') as f:
    f.write('page\tline\tcrop\tstatus\tdoubt_marks\n'); [f.write('\t'.join(map(str, r)) + '\n') for r in index]
c = collections.Counter(r[3] for r in index); print(len(index), 'packets;', dict(c), '; doubt marks total', sum(r[4] for r in index))
