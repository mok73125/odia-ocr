# Settle reader doubt marks {?X|Y} automatically where the VERIFIED font-key rules decide them.
# Logic (conservative): for each doubt mark, substitute each alternative (other marks -> first alt) and count,
# per rule, how often the line spells the rule's reading vs how many of that rule's sorts are printed on the line.
# Spelling FEWER than printed is a proven misreading (the sort is there). An alternative is chosen only if it is the
# ONLY one with no under-spelling while some other alternative under-spells. Everything else is left for a person.
# usage: python3 -I tools/auto_resolve.py P_DIR WITNESS(A|B) OUT_DIR    -> OUT_DIR/pNN.txt + log on stdout
import sys, re, os, glob, unicodedata, collections, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
P, WIT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
nfc = lambda s: unicodedata.normalize('NFC', s)
rules = []
for r in open(f'{P}/notes/fontkey/rules.tsv', encoding='utf-8'):
    if r.startswith('#') or not r.strip(): continue
    cl, reading, *_ = r.rstrip('\n').split('\t'); rules.append(({int(c.strip().lstrip('C')) for c in cl.split(',')}, nfc(reading)))
linemap = {}
for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
    pg, la, cr, s = r.split('\t'); linemap[(pg, la)] = int(cr.split('-L')[1])
d = np.load(f'{P}/notes/fontkey/blobs.npz'); meta, cid = d['meta'], d['cid']
import importlib.util
spec = importlib.util.spec_from_file_location('fk_bounds', f'{P}/tools/fontkey_check.py')
src = open(f'{P}/tools/fontkey_check.py', encoding='utf-8').read()
ns = {'P': P, 'np': np}; exec(src[src.index('bounds_cache = {}'):src.index('flags = 0')], ns); bounds = ns['bounds']
MARK = re.compile(r'\{\?([^}]*)\}')
def under(text, printed):  # total under-spelling across rules
    return sum(max(0, printed[i] - sum(text.count(a) for a in rd.split('|'))) for i, (cl, rd) in enumerate(rules))
def plain(text):  # every mark -> its first alternative ({??..} -> placeholder)
    return MARK.sub(lambda m: m.group(1).split('|')[0], re.sub(r'\{\?\?[^}]*\}', '⍰', text))
stats = collections.Counter()
for f in sorted(glob.glob(f'{P}/witness/{WIT}/p*.txt')):
    pg = os.path.basename(f)[1:3]; out = []
    lines = open(f, encoding='utf-8').read().splitlines()
    # sibling text: other reader lines printed on the same physical line (run-over tails)
    plain_by = {mm.group(1): nfc(mm.group(2)) for mm in (re.match(r'(L\d+) (.*)', l) for l in lines) if mm}
    bycrop = collections.defaultdict(list)
    for (p2, l2), c2 in linemap.items():
        if p2 == pg: bycrop[c2].append(l2)
    for line in lines:
        m0 = re.match(r'(L\d+) (.*)', line); cn = linemap.get((pg, m0.group(1))) if m0 else None
        if not cn: out.append(line); continue
        la, text = m0.group(1), nfc(m0.group(2))
        ya, yb = bounds(int(pg))[cn - 1]
        ids = collections.Counter(int(cid[i]) for i, mm in enumerate(meta) if mm[0] == int(pg) and ya <= mm[2] + mm[4] / 2 <= yb)
        printed = [sum(ids[k] for k in cl) for cl, rd in rules]
        sib = ' ' + ' '.join(plain(plain_by.get(l2, '')) for l2 in bycrop[cn] if l2 != la)
        marks = list(MARK.finditer(text)); new = text
        for mk in reversed(marks):
            alts = mk.group(1).split('|'); stats['marks'] += 1
            if len(alts) < 2 or alts[0].startswith('?'): continue
            scores = [under(plain(text[:mk.start()] + a + text[mk.end():]) + sib, printed) for a in alts]
            ok = [i for i, s in enumerate(scores) if s == min(scores)]
            def residue(a):  # what is left of a string once rule-covered readings are removed
                for cl, rd in sorted(rules, key=lambda x: -len(x[1])):
                    for x in rd.split('|'): a = a.replace(x, '#')
                return a.replace('#', '')
            def only_rule_diff(w, l):  # every span where the winner differs must consist only of rule-covered readings
                import difflib, unicodedata as ud
                comb = lambda ch: ud.category(ch) in ('Mn', 'Mc')
                for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, w, l).get_opcodes():
                    if t == 'equal': continue
                    if i1 == i2: return False                      # winner lacks something the loser has: not proven
                    while i1 > 0 and (comb(w[i1]) or w[i1 - 1] == '\u0B4D'): i1 -= 1   # back to the base consonant
                    while i2 < len(w) and w[i2] in '\u0B3C\u0B4D': i2 += 1            # nukta / virama only
                    if residue(w[i1:i2]): return False
                return True
            if len(ok) == 1 and max(scores) > min(scores) and not all(only_rule_diff(alts[ok[0]], alts[i]) for i in range(len(alts)) if i != ok[0]):
                stats['partial'] += 1; print(f'p{pg} {la}: HINT only {{?{mk.group(1)}}}: rules favour {alts[ok[0]]} but alternatives also differ elsewhere'); continue
            if len(ok) == 1 and max(scores) > min(scores):
                new = new[:mk.start()] + alts[ok[0]] + new[mk.end():]; stats['resolved'] += 1
                print(f'p{pg} {la}: {{?{mk.group(1)}}} -> {alts[ok[0]]}  (under-spelling {scores})')
        out.append(f'{la} {new}')
    open(f'{OUT}/p{pg}.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(f"{WIT}: {stats['resolved']} of {stats['marks']} doubt marks settled by verified rules; {stats['partial']} more get a hint only")
