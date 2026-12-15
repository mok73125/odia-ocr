# Concordance for book-wide notes: every printed line containing any of the given Odia forms, with its page/line,
# confidence mark, and the neighbouring lines, from the settled text. So a cross-book note starts from ALL the uses,
# not from the ones a drafter remembered. Matching is on the printed spelling (give variants: ମଥୁରା ମଧୁପୁର ...).
# usage: python3 -I tools/concordance.py P_DIR FORM [FORM ...]
import sys, re, unicodedata
P, forms = sys.argv[1], [unicodedata.normalize('NFC', f) for f in sys.argv[2:]]
lines, pg = [], None
for l in open(f'{P}/text/artha_koili_1957.md', encoding='utf-8'):
    m = re.match(r'## page (\d\d)', l)
    if m: pg = m.group(1); continue
    m = re.match(r'(L\d+)\s+(.*)', l.rstrip('\n'))
    if m: lines.append((pg, m.group(1), unicodedata.normalize('NFC', m.group(2))))
n = 0
for i, (pg, la, t) in enumerate(lines):
    hit = [f for f in forms if f in t]
    if not hit: continue
    n += 1; prev = lines[i - 1][2] if i else ''; nxt = lines[i + 1][2] if i + 1 < len(lines) else ''
    print(f'p{pg} {la} [{", ".join(hit)}]  {t}\n      before: {prev}\n      after:  {nxt}')
print(f'{n} lines')
