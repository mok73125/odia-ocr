# Assemble the 1957 diplomatic text from all settled sources, in page/line order:
# gold/final.tsv (test lines) > witness/J/settled.tsv (agent-settled, corrections applied) > A==B agreed lines.
# Marks each line's confidence ([m] medium, [l] low; high/gold unmarked) so translation knows where the text is soft.
# usage: python3 -I tools/build_text.py P_DIR OUT.md
import sys, re, glob, unicodedata
P = sys.argv[1] if len(sys.argv) > 1 else '.'; OUT = sys.argv[2] if len(sys.argv) > 2 else f'{P}/text/artha_koili_1957.md'; nfc = lambda s: unicodedata.normalize('NFC', ' '.join(s.split()))
text = {}
for f in sorted(glob.glob(f'{P}/witness/A/p*.txt')):
    pg = f[-6:-4]
    if pg == '02': continue
    B = {}
    for l in open(f.replace('/A/', '/B/'), encoding='utf-8'):
        m = re.match(r'(L\d+) (.*)', l)
        if m: B[m.group(1)] = m.group(2)
    for m in re.finditer(r'^(L\d+)\s?(.*)$', open(f, encoding='utf-8').read().split('## Notes')[0], flags=re.M):
        a = m.group(2)
        text[(pg, m.group(1))] = (nfc(a), 'agreed') if '{' not in a and nfc(a) == nfc(B.get(m.group(1), '{')) else (nfc(re.sub(r'\{\?([^|}]*)[^}]*\}', r'\1', a)), 'UNSETTLED')
for l in open(f'{P}/witness/J/settled.tsv', encoding='utf-8'):
    c = l.rstrip('\n').split('\t'); text[(c[0], c[1])] = (nfc(c[2]), c[3])
for l in open(f'{P}/gold/final.tsv', encoding='utf-8'):
    c = l.rstrip('\n').split('\t'); text[(c[0], c[1])] = (nfc(c[2]), 'gold-' + c[3])
mark = {'medium': ' [m]', 'low': ' [l]', 'gold-low': ' [l]', 'gold-medium': ' [m]', 'UNSETTLED': ' [UNSETTLED]'}
out, cnt = ['# Artha Koili, 1957 printing — diplomatic text (assembled)', '', '[m] = medium, [l] = low confidence; unmarked = high, gold or agreed by both readers and spot-checked', ''], {}
for pg in sorted({k[0] for k in text}):
    out += [f'## page {pg}', '']
    for (p, la) in sorted([k for k in text if k[0] == pg], key=lambda k: int(k[1][1:])):
        t, c = text[(p, la)]; cnt[c] = cnt.get(c, 0) + 1
        out.append(f'{la}  {t}{mark.get(c, "")}')
    out.append('')
open(OUT, 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print(len(text), 'lines', cnt)
