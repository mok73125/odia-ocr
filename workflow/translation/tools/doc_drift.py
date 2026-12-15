# Full drift check between the local mirrors and the published document (replaces the 8-phrase probe as the real check).
# Get the export first, without passing it through the conversation (2026-10-27 route):
#   Docs create object=blob engine=blob payload {"from":{"object":"file","id":"<tab file id>"},"format":"markdown"}
#     -> data.asset = <32-hex id>;  Artifact read url=<doc link> path=<asset id> out_dir=<dir>  -> <dir>/<id>.md
# Then: python3 -I tools/doc_drift.py P_DIR EXPORT.md
# Compares paragraph by paragraph after normalising markdown (bold/italics, escapes, list numbers, chips, spacing).
# Reports (a) mirror paragraphs not found in the document (drift: a mirror says something the doc does not), and
# (b) document paragraphs found in no mirror (unmirrored text: edit those only after reading the doc).
import sys, re, unicodedata, glob, os, html
P, EXP = sys.argv[1], sys.argv[2]
MIRRORS = ['front_doc.md', 'method_doc.md', 't1_doc_part1.md', 't1_doc_notes1_16.md', 't1_doc_part2.md', 't2_clean.md', 't3_clean.md',
           't4_clean.md', 'openq_all.md', 'notes_book.md']
def norm(s):
    s = unicodedata.normalize('NFC', html.unescape(s))
    s = re.sub(r'<!--.*?-->', ' ', s)
    s = re.sub(r'^\s*(#+|\d+\.|[-*+])\s+', '', s)          # heading / list markers
    s = re.sub(r'\\([\[\]()*_#.!+-])', r'\1', s); s = s.replace('\\', ' ')   # export escapes \[ ; mirror line-ends are \\
    s = re.sub(r'[*_`]+', '', s)                            # emphasis
    s = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s)         # links -> text
    s = re.sub(r'[“”]', '"', s); s = re.sub(r"[‘’]", "'", s)
    s = re.sub(r'\s+\]', ']', s); s = re.sub(r'\[\s+', '[', s)  # export writes [I ]
    return ' '.join(s.split())
def paras(text):
    out = []
    for block in re.split(r'\n\s*\n', text):
        for line in block.split('\n'):            # list items and hard-broken lines are separate units
            n = norm(line)
            if len(n) >= 25: out.append(n)
    return out
doc = norm(open(EXP, encoding='utf-8').read().replace('\n', ' '))
docparas = paras(open(EXP, encoding='utf-8').read())
seen_in_mirrors = set(); drift = 0; total = 0
for m in MIRRORS:
    f = f'{P}/translation/{m}'
    if not os.path.exists(f): print(f'MISSING MIRROR FILE {m}'); continue
    for para in paras(open(f, encoding='utf-8').read()):
        total += 1; seen_in_mirrors.add(para)
        if para not in doc:
            # locate the first differing position via the longest prefix that is in the doc
            lo, hi = 0, len(para)
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if para[:mid] in doc: lo = mid
                else: hi = mid - 1
            drift += 1; print(f'DRIFT {m}: "…{para[max(0, lo - 40):lo]}⟦{para[lo:lo + 60]}⟧…"')
# whole mirror text with lines joined: a doc paragraph that joins a heading and its text with a line break still matches
mirrored = ' '.join(norm(open(f'{P}/translation/{m}', encoding='utf-8').read().replace('\n', ' ')) for m in MIRRORS if os.path.exists(f'{P}/translation/{m}'))
unm = [d for d in docparas if d not in mirrored]
print(f'{total} mirror paragraphs checked: {drift} not found in the document')
print(f'{len(unm)} document paragraphs found in no mirror' + (':' if unm else ''))
for d in unm[:40]: print('  UNMIRRORED:', d[:110])
