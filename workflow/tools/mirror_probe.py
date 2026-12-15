# Drift check between the local mirror files and the live document, in ONE docs search call:
# picks N plain-text phrases (no markdown, unique across all mirrors) from each mirror file and prints a regex that
# alternates them. Run the docs search with that pattern; hits should equal the number of phrases. Any missing phrase
# means the document and the local file have drifted there (it lists the phrases so you can search them one by one).
# The docs search caps a pattern at 256 characters, so phrases are short and packed into as many patterns as needed.
# usage: python3 -I tools/mirror_probe.py N FILE [FILE ...]   -> pattern on line 1, then the phrases
import sys, re, random
N, files = int(sys.argv[1]), sys.argv[2:]
texts = {f: open(f, encoding='utf-8').read() for f in files}
allt = '\n'.join(texts.values())
rnd = random.Random(1); out = []
for f, t in texts.items():
    cands = [m.group(0).strip() for m in re.finditer(r'[A-Za-z][A-Za-z ,;\'-]{16,22}[a-z]', t)]
    cands = [c for c in cands if allt.count(c) == 1 and '*' not in c]
    out += rnd.sample(cands, min(N, len(cands)))
pats, cur = [], ''
for p in out:
    q = re.sub(r'([.^$*+?()\[\]{}|\\])', r'\\\1', p)
    if cur and len(cur) + 1 + len(q) > 256: pats.append(cur); cur = q
    else: cur = q if not cur else cur + '|' + q
if cur: pats.append(cur)
for x in pats: print(x)
print(f'# {len(out)} phrases in {len(pats)} pattern(s)')
