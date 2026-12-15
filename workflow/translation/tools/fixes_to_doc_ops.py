# Turn the checked fixes TSV (file, old, new, why) into ONE docs update payload of targeted find/replace ops, so the
# published document is corrected in place: no re-upload of whole sections, people's edits and comments elsewhere
# stay intact, and the docs tool refuses any op whose text no longer matches (so a changed spot is never overwritten).
# Markdown markers (*, **, backslash line ends) are stripped from 'old' (the doc is searched as plain text); 'new' is sent
# as markdown (2026-10-27: sending it as plain text let the first character's italics spread over the whole replacement).
# Splits into several payloads if the 32 KB per-call cap would be exceeded.
# usage: python3 -I tools/fixes_to_doc_ops.py FIXES.tsv OUT_PREFIX   -> OUT_PREFIX_1.json, _2.json ...
import sys, json, re
FIX, OUT = sys.argv[1], sys.argv[2]
plain = lambda s: re.sub(r'^\s*(\d+\.|-)\s+', '', re.sub(r'\\$', '', re.sub(r'\*+', '', s)))  # list markers are not text in the doc
ops = []
for l in open(FIX, encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if len(c) < 3 or c[0] == 'file' or l.startswith('#'): continue
    new = re.sub(r'^\s*(\d+\.|-)\s+', '', c[2]) if re.match(r'^\s*(\d+\.|-)\s', c[1]) else c[2]
    # the shape the docs tool accepted on 2026-10-27 (rev 129); the older nested 'find' form was refused
    ops.append({'op': 'replace', 'target': {'kind': 'find', 'text': plain(c[1])},
                'with': {'as': 'markdown', 'from': {'kind': 'inline', 'content': re.sub(r'\\$', '', new)}}})
parts, cur = [], []
for o in ops:
    if len(json.dumps({'ops': cur + [o]}, ensure_ascii=False).encode()) > 30000: parts.append(cur); cur = []
    cur.append(o)
if cur: parts.append(cur)
for i, p in enumerate(parts, 1):
    json.dump({'ops': p}, open(f'{OUT}_{i}.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(f'{len(ops)} ops in {len(parts)} payload(s)')
print('send each with: mcp__Claude_Docs__update container={"kind":"project","id":"<YOUR DOC ID>"} '
      'ref={"object":"node","id":"<YOUR SECTION NODE ID>"} engine="prose" payload=<the json file>')
