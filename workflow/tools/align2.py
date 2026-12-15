# Multi-witness comparison for the 1957 text.
# Readers: A, B (line-numbered, blind). Machines: G (Google Drive OCR), L (Google Lens), T (Tesseract).
# For every A/B disagreement, find the matching passage in each machine text using the surrounding
# context (2 words either side), and record which reader's primary reading each machine supports.
# Auto-suggestion rule (conservative): a reading is SUGGESTED when it appears verbatim in BOTH G and L
# and the other reader's reading appears in neither. Everything else goes to manual review by image.
# Machine gaps (Drive OCR drops lines) count as "no evidence", never as support for either side.
# usage: python3 -I tools/align2.py P_DIR [pages...]
# writes P/notes/disagreements2.md and P/notes/disagreements2.tsv
import sys, re, os, difflib, unicodedata
P = sys.argv[1]
import glob as _g, re as _re
def _pages(P): return sorted(int(_re.search(r'p-(\d+)\.png', f).group(1)) for f in _g.glob(f'{P}/src/pages/p-*.png'))  # every page image present
pages = sys.argv[2:] or [f'{n:02d}' for n in _pages(P)]
nfc = lambda s: unicodedata.normalize('NFC', s)

def prim(s):
    s = re.sub(r'\{\?\?[^}]*\}', '?', s)
    return re.sub(r'\{\?([^|}]*)(\|[^}]*)?\}', r'\1', s)

def load(w, pg):
    f = f'{P}/witness/{w}/p{pg}.txt'
    if not os.path.exists(f): return None
    out = []
    for ln in open(f, encoding='utf-8').read().split('## Notes')[0].splitlines():
        m = re.match(r'^(L\d+)\s?(.*)$', ln)
        if m: out.append((m.group(1), nfc(m.group(2).strip())))
    return out

def machine(name, pg):
    paths = {'G': f'{P}/witness/G/AK1957_p{pg}.txt', 'L': f'{P}/witness/L/p{pg}.txt', 'T': f'{P}/witness/ocr/p{pg}.txt'}
    f = paths[name]
    if not os.path.exists(f): return []
    t = open(f, encoding='utf-8').read()
    t = t.split('Image labels')[0]
    t = re.sub(r'^# source:.*$', '', t, flags=re.M).replace('\\', '')
    t = re.sub(r'[।॥|!]+', ' ', nfc(t))
    return t.split()

def clean(tokens): return [re.sub(r'[।॥|!,.\-]+', '', x) for x in tokens if re.sub(r'[।॥|!,.\-]+', '', x)]

def window(mtoks, ctx):
    """best window in machine tokens for a context token list; returns (tokens, ratio)"""
    if not mtoks or not ctx: return [], 0.0
    key = ' '.join(ctx); best, bs = [], 0.0
    n = len(ctx)
    for L in (n - 1, n, n + 1):
        if L < 1: continue
        for i in range(0, max(1, len(mtoks) - L + 1)):
            cand = mtoks[i:i + L]
            r = difflib.SequenceMatcher(None, ' '.join(cand), key, autojunk=False).ratio()
            if r > bs: best, bs = cand, r
    return best, bs

def contains(win, phrase):
    ph = phrase.split()
    if not ph: return False
    for i in range(len(win) - len(ph) + 1):
        if win[i:i + len(ph)] == ph: return True
    return False

rows, md = [], ['# Multi-witness disagreements (tools/align2.py; generated)\n']
stats = {'total': 0, 'suggestA': 0, 'suggestB': 0, 'manual': 0}
for pg in pages:
    A, B = load('A', pg), load('B', pg)
    if not A or not B: continue
    M = {k: clean(machine(k, pg)) for k in 'GLT'}
    at = [clean(prim(t).split()) for _, t in A]; bt = [clean(prim(t).split()) for _, t in B]
    flatA = [(A[i][0], w) for i, ws in enumerate(at) for w in ws]
    flatB = [(B[i][0], w) for i, ws in enumerate(bt) for w in ws]
    wa, wb = [w for _, w in flatA], [w for _, w in flatB]
    sm = difflib.SequenceMatcher(None, wa, wb, autojunk=False)
    md.append(f'\n## page {pg}\n')
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal': continue
        stats['total'] += 1
        ra, rb = ' '.join(wa[i1:i2]), ' '.join(wb[j1:j2])
        before, after = wa[max(0, i1 - 2):i1], wa[i2:i2 + 2]
        lineA = flatA[i1][0] if i1 < len(flatA) else flatA[-1][0]
        lineB = flatB[j1][0] if j1 < len(flatB) else flatB[-1][0]
        sup = {}
        wins = {}
        for k in 'GLT':
            ctxA = before + ra.split() + after; ctxB = before + rb.split() + after
            wA, rA = window(M[k], ctxA); wB, rB = window(M[k], ctxB)
            win = wA if rA >= rB else wB
            wins[k] = ' '.join(win) if max(rA, rB) >= 0.55 else '(no match)'
            sa = bool(ra) and contains(win, ra) and max(rA, rB) >= 0.55
            sb = bool(rb) and contains(win, rb) and max(rA, rB) >= 0.55
            sup[k] = 'A' if sa and not sb else 'B' if sb and not sa else 'both' if sa and sb else '-'
        if sup['G'] == 'A' and sup['L'] == 'A': sug = 'A'
        elif sup['G'] == 'B' and sup['L'] == 'B': sug = 'B'
        else: sug = 'manual'
        stats['suggestA' if sug == 'A' else 'suggestB' if sug == 'B' else 'manual'] += 1
        did = f'p{pg}-{stats["total"]}'
        rows.append('\t'.join([did, pg, lineA, lineB, ra or '∅', rb or '∅', sup['G'], sup['L'], sup['T'], sug]))
        md.append(f'- **{did}** A.{lineA}/B.{lineB} … {" ".join(before)} ⟨?⟩ {" ".join(after)}\n'
                  f'  - A `{ra or "∅"}` | B `{rb or "∅"}` → G:{sup["G"]} L:{sup["L"]} T:{sup["T"]} ⇒ **{sug}**\n'
                  f'  - G: `{wins["G"]}`\n  - L: `{wins["L"]}`\n')
md.insert(1, f'Totals: {stats}\n')
open(f'{P}/notes/disagreements2.md', 'w', encoding='utf-8').write('\n'.join(md))
open(f'{P}/notes/disagreements2.tsv', 'w', encoding='utf-8').write('id\tpage\tlineA\tlineB\tA\tB\tG\tL\tT\tsuggest\n' + '\n'.join(rows))
print(stats)
