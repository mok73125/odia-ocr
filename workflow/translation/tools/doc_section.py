# Turn one (fixed) translation draft into the markdown for its section of the Docs artifact:
# "## Pages a–b" + each "## Page NN" demoted to "### Page NN", notes headings demoted to "#### Notes …",
# working sections dropped (Progress, Handoff, Coverage, Summary, Conventions, Open questions -> written to a side file).
# usage: python3 -I tools/doc_section.py DRAFT.md OUT.md OPENQ_OUT.md
import sys, re
src, out, oq = sys.argv[1], sys.argv[2], sys.argv[3]
t = open(src, encoding='utf-8').read()
pages = re.findall(r'^## Page (\d\d)', t, flags=re.M)
secs = re.split(r'(?m)^(?=## )', t); body, qs = [], []
for s in secs:
    if not s.startswith('## '): continue
    head = s.split('\n', 1)[0].lower()
    if 'open question' in head: qs.append(s.split('\n', 1)[1].strip()); continue
    if 'handoff' in head:
        m = re.search(r'(?ims)(?:^#+\s*|\*\*)open questions.*?\n(.*?)(?=^#+\s|^\*\*[A-Z]|\Z)', s)
        if m: qs.append(m.group(1).strip())
        continue
    if any(d in head for d in ('progress', 'coverage', 'summary', 'conventions', 'change')): continue
    s = re.sub(r'(?m)^### ', '#### ', s); s = re.sub(r'(?m)^## ', '### ', s)
    body.append(s.rstrip())
title = f'## Pages {int(pages[0])}–{int(pages[-1])}' if pages else '## Pages'
open(out, 'w', encoding='utf-8').write(title + '\n\n' + '\n\n'.join(body) + '\n')
open(oq, 'w', encoding='utf-8').write('\n\n'.join(qs) + '\n')
print(out, len(' '.join(body).split()), 'words;', len(qs), 'open-question blocks')
