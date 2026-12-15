# Ingest a judging agent's TSV (page, line, reading, confidence, evidence) and
#  (a) if the lines are gold lines: score it against gold/final.tsv (CER per line, per confidence level, worst diffs);
#  (b) otherwise: store it in witness/J/settled.tsv (one row per line; newer rows replace older) and write training
#      pairs train/settled_pairs.tsv for high-confidence lines not in the gold set (the pipeline's leak guard re-checks).
# usage: python3 -I tools/judge_ingest.py P_DIR AGENT.tsv
import sys, os, re, unicodedata, collections, difflib
P, F = sys.argv[1], sys.argv[2]
nfc = lambda s: unicodedata.normalize('NFC', ' '.join(s.split()))
def ed(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]
rows = []
for r in open(F, encoding='utf-8'):
    c = r.rstrip('\n').split('\t')
    if len(c) < 4 or not re.fullmatch(r'p?\d\d', c[0].strip()): continue
    rows.append((c[0].strip().lstrip('p').zfill(2), c[1].strip(), nfc(c[2]), c[3].strip().lower(), c[4] if len(c) > 4 else ''))
gold = {(r.split('\t')[0], r.split('\t')[1]): nfc(r.split('\t')[2]) for r in open(f'{P}/gold/final.tsv', encoding='utf-8')}
scored = [r for r in rows if (r[0], r[1]) in gold]
if scored:
    E = collections.Counter(); N = collections.Counter(); wrong = 0
    for pg, la, t, conf, ev in scored:
        g = gold[(pg, la)]; e = ed(t, g); E[conf] += e; N[conf] += len(g); E['all'] += e; N['all'] += len(g)
        if e:
            wrong += 1
            ops = [f'{g[i1:i2] or "∅"}→{t[j1:j2] or "∅"}' for o, i1, i2, j1, j2 in difflib.SequenceMatcher(None, g, t, autojunk=False).get_opcodes() if o != 'equal']
            print(f'p{pg} {la} [{conf}] {e} err: ' + '; '.join(ops))
    print(f'{len(scored)} gold lines judged, {len(scored) - wrong} exactly right')
    for k in N: print(f'  {k:7s} CER {100 * E[k] / N[k]:.1f}%  ({N[k]} chars)')
rest = [r for r in rows if (r[0], r[1]) not in gold]
if rest:
    os.makedirs(f'{P}/witness/J', exist_ok=True); path = f'{P}/witness/J/settled.tsv'; cur = {}
    if os.path.exists(path):
        for r in open(path, encoding='utf-8'):
            c = r.rstrip('\n').split('\t'); cur[(c[0], c[1])] = c
    for pg, la, t, conf, ev in rest: cur[(pg, la)] = [pg, la, t, conf, ev]
    # standing corrections (judge/corrections.tsv) are applied after every ingest, so re-ingesting never undoes them
    cf = f'{P}/judge/corrections.tsv'
    if os.path.exists(cf):
        for r in open(cf, encoding='utf-8'):
            if r.startswith('#') or not r.strip(): continue
            pg, la, old, new, why = (r.rstrip('\n').split('\t') + [''] * 5)[:5]
            v = cur.get((pg, la))
            if v and unicodedata.normalize('NFC', old) in v[2]:
                v[2] = v[2].replace(unicodedata.normalize('NFC', old), unicodedata.normalize('NFC', new))
                if v[3] == 'high' and 'analogy' in why: v[3] = 'medium'
                if why and why not in v[4]: v[4] += f'; corrected: {why}'
    open(path, 'w', encoding='utf-8').writelines('\t'.join(v) + '\n' for k, v in sorted(cur.items()))
    lm = {}
    for r in open(f'{P}/notes/linemap.tsv').read().splitlines()[1:]:
        pg, la, cr, s = r.split('\t'); lm[(pg, la)] = cr
    shared = collections.Counter(lm.values())
    pairs = [(f'st_{pg}_{lm[(pg, la)].split("-")[1]}', f'lines_v2/{lm[(pg, la)]}.png', v[2]) for (pg, la), v in sorted(cur.items())
             if v[3] == 'high' and (pg, la) in lm and shared[lm[(pg, la)]] == 1]
    open(f'{P}/train/settled_pairs.tsv', 'w', encoding='utf-8').writelines('\t'.join(p) + '\n' for p in pairs)
    print(f'{len(rest)} non-gold lines stored ({len(cur)} total settled); {len(pairs)} high-confidence training pairs written')
