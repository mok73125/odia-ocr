# Merge translation drafts translation/t1..t4.md into one document: front matter + each batch's pages with that batch's
# notes right after them (note numbers restart per batch, so each batch's notes are headed with its page range) +
# an appendix of all open questions. Drops working sections (Progress, Handoff, Coverage, Summary).
# usage: python3 -I tools/assemble_translation.py P_DIR FRONT.md OUT.md
import sys, re, glob
P, FRONT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
DROP = ('progress', 'handoff', 'coverage', 'summary', 'conventions')
out = [open(FRONT, encoding='utf-8').read().rstrip(), '']
openq = []
for f in sorted(glob.glob(f'{P}/translation/t[0-9].md')):
    t = open(f, encoding='utf-8').read()
    pages = re.findall(r'^## Page (\d\d)', t, flags=re.M)
    rng = f'pages {pages[0]}–{pages[-1]}' if pages else f
    secs = re.split(r'(?m)^(?=## )', t)
    body = []
    for s in secs:
        head = s.split('\n', 1)[0].lower()
        if not s.startswith('## '): continue
        if 'handoff' in head:  # some drafts keep their open questions inside the handoff section
            m = re.search(r'(?ims)^#+\s*open questions.*?\n(.*?)(?=^#+\s|\Z)', s)
            if m: openq.append(f'### {rng}\n\n' + m.group(1).strip())
            continue
        if any(d in head for d in DROP): continue
        if 'open question' in head:
            openq.append(f'### {rng}\n\n' + s.split('\n', 1)[1].strip()); continue
        if head.startswith('## notes'):
            s = f'### Notes to {rng}\n' + s.split('\n', 1)[1]
        body.append(s.rstrip())
    out += [f'<!-- from {f.split("/")[-1]} -->'] + body + ['']
if openq: out += ['## Appendix: open questions', ''] + openq
open(OUT, 'w', encoding='utf-8').write('\n\n'.join(x for x in out if x is not None) + '\n')
print(OUT, sum(len(x.split()) for x in out), 'words;', len(openq), 'open-question sections')
