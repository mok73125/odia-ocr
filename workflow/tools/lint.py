# Orthography lint for Odia transcriptions: flags character sequences that cannot occur in
# well-formed Odia print, so misreadings that "look plausible" get a second look.
# usage: python3 -I tools/lint.py FILE [FILE...]
import sys, re, unicodedata

V_SIGNS = 'ାିୀୁୂୃୄେୈୋୌୢୣ'
INDEP_V = 'ଅ-ଔୠୡ'
CONS = 'କ-ହଡ଼ଢ଼ୟୱ'
HAL = '୍'; NUK = '଼'; MODS = 'ଁଂଃ'
rules = [
    (rf'[{V_SIGNS}][{V_SIGNS}]', 'two vowel signs in a row'),
    (rf'(^|[\s।॥\-]|[{INDEP_V}])[{V_SIGNS}]', 'vowel sign with no consonant before it'),
    (rf'[{INDEP_V}]{HAL}', 'halanta after an independent vowel'),
    (rf'{HAL}[{V_SIGNS}{MODS}]', 'halanta followed by a vowel sign or modifier'),
    (rf'{HAL}{HAL}', 'double halanta'),
    (rf'[{MODS}][{V_SIGNS}]', 'anusvāra/candrabindu/visarga before a vowel sign'),
    (rf'[{MODS}]{{2,}}', 'two modifiers in a row'),
    (rf'(^|[^ଡଢ]){NUK}', 'nukta not on ଡ/ଢ'),
    (r'[ऀ-ॣ०-ॿ]', 'Devanagari character other than the dandas (wrong script)'),
    (r'[ঀ-৿]', 'Bengali character (wrong script)'),
    (r'[A-Za-z]', 'Latin letter'),
]
bad = 0
for f in sys.argv[1:]:
    for i, ln in enumerate(open(f, encoding='utf-8'), 1):
        if not re.match(r'^(L\d+|\[header\])\s', ln): continue   # only transcribed lines
        if unicodedata.normalize('NFC', ln) != ln:
            print(f'{f}:{i}: not NFC'); bad += 1
        body = re.sub(r'^(L\d+|\[header\]|\[footer\])\s?', '', ln)
        body = re.sub(r'\{[^}]*\}', 'କ', body)   # a marked doubt stands in for one letter (avoids false 'no consonant' flags)
        if body.strip() == 'none': continue
        for pat, msg in rules:
            for m in re.finditer(pat, body):
                print(f'{f}:{i}: {msg}: …{body[max(0, m.start() - 4):m.end() + 3].strip()}…'); bad += 1
print(f'{bad} flags')
