# For every word the word-level font check flags, propose the smallest edit that makes the flagged word spell the
# missing verified reading: replace one akshara (or vowel sign) inside the word by the rule reading, or insert it.
# A proposal is kept only if the WHOLE line then passes both font checks with no new flags. Output = suggestions for a
# person to accept into judge/corrections.tsv; nothing is changed automatically.
# usage: python3 -I tools/propose_fixes.py P_DIR TEXT.tsv
import sys, re, subprocess, tempfile, os, unicodedata
P, TXT = sys.argv[1], sys.argv[2]; nfc = lambda s: unicodedata.normalize('NFC', s)
def run(tool, rows):
    with tempfile.NamedTemporaryFile('w', suffix='.tsv', delete=False, encoding='utf-8') as f:
        f.writelines('\t'.join(r) + '\n' for r in rows); fn = f.name
    out = subprocess.run(['python3', '-I', f'{P}/tools/{tool}', P, fn], capture_output=True, text=True).stdout; os.unlink(fn)
    return [l for l in out.splitlines() if ' print has ' in l]
rows = {}
for r in open(TXT, encoding='utf-8'):
    c = r.rstrip('\n').split('\t')
    if len(c) >= 3 and c[0].strip().lstrip('p').isdigit(): rows[(c[0].strip().lstrip('p').zfill(2), c[1].strip())] = nfc(c[2])
flags = run('fontkey_words.py', [[k[0], k[1], v] for k, v in rows.items()])
AKS = re.compile(r'[ଅ-ହଡ଼-ୡ](?:଼)?(?:୍[ଅ-ହ](?:଼)?)*[ା-ୌ୕-ୗଁ-ଃ]*|.')
done = set()
for fl in flags:
    m = re.match(r'p(\d\d) (L\d+) word (\d+) "([^"]*)": print has \d+× "([^"]*)"', fl)
    if not m: continue
    pg, la, k, word, rd = m.group(1), m.group(2), int(m.group(3)), m.group(4), nfc(m.group(5))
    if (pg, la, word, rd) in done: continue
    done.add((pg, la, word, rd)); text = rows[(pg, la)]
    aks = AKS.findall(word); cands = {}
    SIGN = '\u0B3E\u0B3F\u0B40\u0B41\u0B42\u0B43\u0B47\u0B48\u0B4B\u0B4C'
    for alt in rd.split('|'):
        b = alt[0]
        for i, ch in enumerate(word):
            if ch != b: continue
            j = i + 1
            while j < len(word) and word[j] in SIGN: j += 1          # vowel signs only; keep ଁ/ଂ
            ends_sign = alt[-1] in SIGN
            if j > i + 1 and ends_sign: cands.setdefault(word[:i] + alt + word[j:], 0)  # swap vowel sign (ଛୁ->ଛି, ହୁଁ->ହିଁ)
            cands.setdefault(word[:i] + alt + word[i + 1:], 0 if not ends_sign else 1)          # expand letter (ଜ->ଜ୍ଜ, ତ->ତି)                                  # expand letter (ଜ->ଜ୍ଜ, ତ->ତି)
        for i in range(len(aks)):
            cands.setdefault(''.join(aks[:i] + [alt] + aks[i + 1:]), 2)
            cands.setdefault(''.join(aks[:i] + [alt] + aks[i:]), 3)
    good = []
    for cw in sorted(cands, key=lambda w: (cands[w], abs(len(w) - len(word)))):
        if cw == word: continue
        nt = text.replace(word, cw, 1)
        if not run('fontkey_words.py', [[pg, la, nt]]) and not run('fontkey_check.py', [[pg, la, nt]]): good.append(cw)
    good = good[:3]
    print(f'p{pg} {la}: "{word}" (missing printed "{rd}") -> ' + (' | '.join(good) if good else 'no single edit passes'))
