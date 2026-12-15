# Mechanical checks on translation drafts (translation/t*.md) against the assembled text:
#  1. coverage: every Odia line (page, L) falls inside some "pNN Lxx–Lyy" range in a draft; overlaps/duplicates listed
#  2. uncertainty: every [m]/[l] line is mentioned in a note (by "pNN Lxx" or inside a covered range note) — listed if not
#  3. consistency: how each key term is rendered across drafts (first English word(s) after the term), to spot drift
# usage: python3 -I tools/check_translation.py P_DIR
import sys, os, re, glob, collections
P = sys.argv[1]
lines, soft = [], set()
for l in open(f'{P}/text/artha_koili_1957.md', encoding='utf-8'):
    m = re.match(r'## page (\d\d)', l)
    if m: pg = m.group(1); continue
    m = re.match(r'(L\d+)\s+(.*)', l)
    if m:
        lines.append((pg, int(m.group(1)[1:])))
        if re.search(r'\[(m|l)\]\s*$', m.group(2)): soft.add((pg, int(m.group(1)[1:])))
cov = collections.Counter(); text = ''
for f in sorted(glob.glob(f'{P}/translation/t*.md')):
    t = open(f, encoding='utf-8').read(); text += t
    for m in re.finditer(r'p(\d\d)\s*L(\d+)\s*(?:[–-]\s*(?:p\d\d\s*)?L?(\d+))?', t):
        a = int(m.group(2)); b = int(m.group(3) or a)
        if b < a or b - a > 12: continue
        for x in range(a, b + 1): cov[(m.group(1), x)] += 1
    # passage labels without a page prefix ("**L03b–L04**") count for the page heading above them
    pg = None
    for line in t.split('\n'):
        h = re.match(r'#+ Page (\d\d)', line)
        if h: pg = h.group(1); continue
        m = re.match(r'\*?\*?L(\d+)[ab]?\s*(?:[–-]\s*(?:p(\d\d)\s*)?L?(\d+)[ab]?)?', line)
        if pg and m:
            a = int(m.group(1)); b = int(m.group(3) or a)
            if m.group(2):  # runs onto the next page
                for x in range(a, 40): cov[(pg, x)] += 1
                for x in range(1, b + 1): cov[(m.group(2), x)] += 1
            elif a <= b <= a + 12:
                for x in range(a, b + 1): cov[(pg, x)] += 1
missing = [k for k in lines if cov[k] == 0]
print(f'coverage: {len(lines) - len(missing)}/{len(lines)} lines referenced in drafts')
if missing: print('  not referenced:', ' '.join(f'p{p} L{n:02d}' for p, n in missing))
unnoted = [k for k in sorted(soft) if not re.search(rf'p{k[0]}\s*L0?{k[1]}\b', text)]
print(f'uncertain lines [m]/[l]: {len(soft)}; not mentioned by exact line anywhere: {len(unnoted)} (may be covered by a range note — check)')
terms = {'piṇḍa': r'pi[ṇn][ḍd]a', 'jīva': r'j[īi]va', 'parama': r'parama\b', 'brahmajñāna': r'brahmaj[ñn]', 'koili': r'koil[iy]',
         'śūnya': r'[śs][ūu]nya', 'brahmāṇḍa': r'brahm[āa][ṇn][ḍd]a'}
for name, rx in terms.items():
    hits = collections.Counter(re.findall(rf'(?i){rx}\S*\s*\(?([^)\n,;.]{{0,30}})', text))
    if hits: print(f'term {name}: ' + '; '.join(f'"{h.strip()}"×{n}' for h, n in hits.most_common(5)))
# Confidence marks: every "pNN LNN [l]" / "[m]" in the published section mirrors must match the line's current
# confidence in the transcription (added 2026-10-27: a line raised to medium kept its [l] mark in note 33).
_conf = {}
for _f in (f'{P}/witness/J/settled.tsv', f'{P}/gold/final.tsv'):
    if not os.path.exists(_f): continue
    for _l in open(_f, encoding='utf-8'):
        _c = _l.rstrip('\n').split('\t')
        if len(_c) > 3 and _c[0].isdigit(): _conf[(_c[0], _c[1])] = _c[3]
_stale = 0
for _f in ['t1_doc_part1.md', 't1_doc_notes1_16.md', 't1_doc_part2.md', 't2_clean.md', 't3_clean.md', 't4_clean.md', 'openq_all.md', 'notes_book.md']:
    if not os.path.exists(f'{P}/translation/{_f}'): continue  # mirrors you do not have
    for _n, _line in enumerate(open(f'{P}/translation/{_f}', encoding='utf-8'), 1):
        for _m in re.finditer(r'p(\d\d) L(\d\d)[ab]?\s*\[(l|m)\]', _line):
            _want = {'low': 'l', 'medium': 'm', 'high': '-'}.get(_conf.get((_m.group(1), 'L' + _m.group(2)), '?'), '?')
            if _want != _m.group(3):
                _stale += 1; print(f'STALE MARK {_f}:{_n}: p{_m.group(1)} L{_m.group(2)} marked [{_m.group(3)}], line is now {_conf.get((_m.group(1), "L" + _m.group(2)))}')
print(f'confidence marks: {_stale} stale')
