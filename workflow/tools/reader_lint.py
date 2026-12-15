# Reader-facing lint for the published translation mirrors: flags working remarks that should not reach readers
# (review/draft/batch/house-style/file names/change history/"not checked by me" asides), and internal labels used
# without definition. Prints file:line and the matched phrase in context. Exit 1 if anything is found.
# usage: python3 -I tools/reader_lint.py FILE [FILE ...]
import sys, re
PAT = [r'\breview(?:_v\d|er)?\b', r'\bdraft\b', r'\bbatch\b', r'house (?:style|rendering|note|decision)', r'HOUSE_STYLE',
       r'\bSTATUS\b', r'\.png\b', r'k1926_report', r'\bt[1-4]\b', r'\bv[1-3]\b(?! ?leaf| ?"| leaves)', r'withdrawn', r'my earlier',
       r'earlier note', r'fix pass', r'not checked by me', r'not read by me', r'UNRESOLVED', r'\bJ\'s current row\b',
       r'context_terms', r'\bcrop\b']
n = 0
for f in sys.argv[1:]:
    for i, l in enumerate(open(f, encoding='utf-8'), 1):
        for p in PAT:
            for m in re.finditer(p, l):
                n += 1; print(f'{f.split("/")[-1]}:{i}: [{m.group(0)}] …{l[max(0, m.start() - 50):m.end() + 40].strip()}…')
print(f'{n} hits'); sys.exit(1 if n else 0)
