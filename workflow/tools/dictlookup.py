#!/usr/bin/env python3
"""Look up words in Praharaj, Purnachandra Odia Bhashakosha (1931-40), archive.org scan
(item Purnachandra.Odia.Bhashakosha.Complete, digitised by Srujanika).

The archive.org OCR mangles Odia script but reads Praharaj's ROMANISED headword
(printed under each Odia headword) and the English glosses fairly well. So:
  1. search the romanised form  -> volume + scan leaf + OCR snippet
  2. fetch that leaf's page image (full-res JP2 -> PNG), optionally cropped to the hit
  3. READ THE IMAGE: the image, not the OCR, is the authority.

usage:
  python3 -I dictlookup.py search ROMAN [--vol N] [--local]
        ROMAN e.g. Koili, Pinda, Bahurdiba (Praharaj writes the flap  as 'rd',
        e.g. ବାହୁଡ଼ା = Bahurda; OCR may garble diacritics, try variants).
        default: archive.org search-inside API (all 7 vols);
        --local: grep the downloaded _djvu.txt files (no page numbers, gives context).
  python3 -I dictlookup.py page VOL LEAF OUT.png [--box t,b,l,r] [--pad PX]
        fetch scan leaf LEAF of volume VOL (0 = Preface). With --box (from search
        output) crops to that paragraph +/- pad (default 350 px above/below, full width).
  python3 -I dictlookup.py vols      list volumes and their letter ranges
  Other dictionaries (keys: brooks, sutton, sutton-ia, nanda, sukhabodha, pramoda):
  python3 -I dictlookup.py search "Indian cuckoo" --dict sutton   (full-text search; OCR of Odia
        is poor in most of these, so search the ENGLISH gloss, or browse pages)
  python3 -I dictlookup.py page brooks 68 OUT.png   (scan leaf of that dictionary)
  python3 -I dictlookup.py mw ପିଣ୍ଡ [N]   Monier-Williams 1899 (local mw.txt), Odia script or SLP1 key
  python3 -I dictlookup.py leaves nanda              number of scan leaves (via search API)
  python3 -I dictlookup.py head nanda 300 OUT.png [--frac 0.07]
        top strip only (running heads), 1000 px wide: binary-search the alphabet for
        dictionaries whose OCR is useless (nanda, sukhabodha, pramoda).
"""
import json, os, re, subprocess, sys, urllib.parse, urllib.request, io

ID = "Purnachandra.Odia.Bhashakosha.Complete"
VOLS = {
    0: ("Purnachandra.Odia.Bhashakosha-Preface", "Preface"),
    1: ("Purnachandra.Odia.Bhashakosha-Volume.1-The.Vowels", "vowels ଅ-ଔ"),
    2: ("Purnachandra.Odia.Bhashakosha-Volume.2-Consonants-Ka.to.Uan", "କ-ଙ"),
    3: ("Purnachandra.Odia.Bhashakosha-Volume.3-Consonants-Cha.to.Tha", "ଚ-ଠ"),
    4: ("Purnachandra.Odia.Bhashakosha-Volume.4-Consonants-Da.to.Pa", "ଡ-ପ"),
    5: ("Purnachandra.Odia.Bhashakosha-Volume.5-Consonants-Pha.to.Ma", "ଫ-ମ"),
    6: ("Purnachandra.Odia.Bhashakosha-Volume.6-Consonants-Ja.to.Sha", "ଯ-ଶ"),
    7: ("Purnachandra.Odia.Bhashakosha-Volume.7-The.Last.Two.Letters-Sa.to.Ha", "ସ-ହ (where ଷ falls, vol 6 or 7, unchecked)"),
}
# other dictionaries on archive.org: key -> (item id, doc name = file stem without extension)
OTHER = {
    "brooks": ("brooks-an-oriya-and-english-dictionary", "Brooks, An Oriya and English Dictionary (1874)"),
    "sutton": ("in.ernet.dli.2015.109721", "2015.109721.Dictionary-In-Oriya-And-English"),
    "sutton-ia": ("dictionary-oriya-and-english", "Dictionary in Oriya And English, N.A., 328p, GENERALITIES, english (1843)-4990010044942"),
    "nanda": ("SabdatattwabodhaAbhidhana-OriyaEtymologicalDictionary1916.pdf", "SabdatattwabodhaAbhidhana-OriyaEtymologicalDictionary1916"),
    "sukhabodha": ("SukhaBodhaAbhidhana-ConsiseOdiaDictionary1929.pdf", "SukhaBodhaAbhidhana-ConsiseOdiaDictionary1929"),
    "pramoda": ("PramodaAvidhanaByPramodChandraDeb-OdiaDictionary.pdf", "PramodaAvidhanaByPramodChandraDeb-OdiaDictionary"),
}
HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL = os.path.join(HERE, "..", "papers", "dict", "praharaj")


def get(url, timeout=120):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return r.read()


def server_dir(item=ID):
    m = json.loads(get(f"https://archive.org/metadata/{urllib.parse.quote(item)}"))
    return m["server"], m["dir"]


def search(q, vols, item=ID):
    srv, d = server_dir(item)
    for v in vols:
        doc = VOLS[v][0] if item == ID else OTHER[v][1]
        url = (f"https://{srv}/fulltext/inside.php?item_id={urllib.parse.quote(item)}&doc={urllib.parse.quote(doc)}"
               f"&path={urllib.parse.quote(d)}&q={urllib.parse.quote(q)}")
        try:
            res = json.loads(get(url))
        except Exception as e:
            print(f"vol {v}: ERROR {e}")
            continue
        for m in res.get("matches", []):
            txt = re.sub(r"\s+", " ", m["text"]).replace("<IA_FTS_MATCH>", "[[").replace("</IA_FTS_MATCH>", "]]")
            # keep the snippet short around the match
            i = txt.find("[[")
            snip = txt[max(0, i - 80): i + 220]
            for p in m["par"]:
                print(f"vol {v} leaf {p['page']} box {p['t']},{p['b']},{p['l']},{p['r']}  | {snip}")
                break


def search_local(q, vols):
    rx = re.compile(q, re.I)
    for v in vols:
        f = os.path.join(LOCAL, VOLS[v][0] + "_djvu.txt")
        if not os.path.exists(f):
            print(f"vol {v}: missing {f}")
            continue
        lines = open(f, encoding="utf-8", errors="replace").read().split("\n")
        for n, l in enumerate(lines):
            if rx.search(l):
                print(f"vol {v} line {n+1}: {l.strip()[:160]}")


def page(v, leaf, out, box=None, pad=350):
    from PIL import Image
    if isinstance(v, int):
        item, doc = ID, VOLS[v][0]
    else:
        item, doc = OTHER[v]
    q = lambda x: urllib.parse.quote(x)
    url = (f"https://archive.org/download/{q(item)}/{q(doc)}_jp2.zip/{q(doc)}_jp2/{q(doc)}_{leaf:04d}.jp2")
    im = Image.open(io.BytesIO(get(url))).convert("L")
    if box:
        t, b, l, r = box
        im = im.crop((0, max(0, t - pad), im.width, min(im.height, b + pad)))
    im.save(out)
    print(out, im.size, url)


def leafcount(v):
    item, doc = (ID, VOLS[v][0]) if isinstance(v, int) else OTHER[v]
    srv, d = server_dir(item)
    url = (f"https://{srv}/fulltext/inside.php?item_id={urllib.parse.quote(item)}&doc={urllib.parse.quote(doc)}"
           f"&path={urllib.parse.quote(d)}&q=the")
    return json.loads(get(url)).get("page_count")


def head(v, leaf, out, frac=0.07):
    """top strip of a leaf (running heads = first/last headword): for binary search by alphabet."""
    from PIL import Image
    page(v, leaf, out)
    im = Image.open(out)
    im = im.crop((0, 0, im.width, int(im.height * frac)))
    im = im.resize((im.width * 1000 // im.width, im.height * 1000 // im.width))
    im.save(out)


# ---- Monier-Williams (Cologne csl-orig mw.txt, SLP1 keys) ----
MW = os.path.join(HERE, "..", "papers", "dict", "mw", "mw.txt")
_V = {"ଅ": "a", "ଆ": "A", "ଇ": "i", "ଈ": "I", "ଉ": "u", "ଊ": "U", "ଋ": "f", "ୠ": "F", "ଌ": "x",
      "ଏ": "e", "ଐ": "E", "ଓ": "o", "ଔ": "O"}
_M = {"ା": "A", "ି": "i", "ୀ": "I", "ୁ": "u", "ୂ": "U", "ୃ": "f", "ୄ": "F", "େ": "e", "ୈ": "E",
      "ୋ": "o", "ୌ": "O"}
_C = dict(zip("କଖଗଘଙଚଛଜଝଞଟଠଡଢଣତଥଦଧନପଫବଭମଯରଲଳଵୱଶଷସହୟ",
              ["k","K","g","G","N","c","C","j","J","Y","w","W","q","Q","R","t","T","d","D","n",
               "p","P","b","B","m","y","r","l","L","v","v","S","z","s","h","y"]))


def odia_to_slp1(w):
    """naive Odia -> SLP1 (Sanskrit values; ଡ଼/ଢ଼ -> q/Q, ୟ -> y, ବ -> b: also try v!)."""
    w = w.replace("\u0b3c", "")  # nukta
    out, i = [], 0
    while i < len(w):
        ch = w[i]
        if ch in _C:
            out.append(_C[ch]); nx = w[i+1] if i + 1 < len(w) else ""
            if nx == "୍": i += 2; continue
            if nx in _M: out.append(_M[nx]); i += 2; continue
            out.append("a"); i += 1; continue
        if ch in _V: out.append(_V[ch])
        elif ch == "ଂ": out.append("M")
        elif ch == "ଃ": out.append("H")
        elif ch == "ଁ": out.append("~")
        i += 1
    return "".join(out)


def mw(key, maxn=6):
    if any("\u0b00" <= c <= "\u0b7f" for c in key):
        k = odia_to_slp1(key)
        keys = {k, k.replace("b", "v"), k.replace("L", "l"), k.replace("b", "v").replace("L", "l"),
                k.replace("y", "j") if k.startswith("y") else k}
        if k.endswith("a"): keys |= {x[:-1] for x in list(keys)}  # inherent final a dropped in Odia speech
    else:
        keys = {key}
    print("SLP1 keys tried:", sorted(keys))
    n, show, buf = 0, False, []
    for line in open(MW, encoding="utf-8"):
        if line.startswith("<L>"):
            m = re.search(r"<pc>([^<]+)<k1>([^<]+)<", line)
            show = bool(m and m.group(2) in keys)
            if show:
                n += 1
                if n > maxn: break
                print(f"--- MW p.{m.group(1)} k1={m.group(2)}")
        elif show and not line.startswith("<LEND>"):
            print("   ", line.rstrip()[:300])
    if n == 0:
        print("no MW headword match")


def main(a):
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); return
    cmd = a[0]
    if cmd == "vols":
        for k, (d, r) in VOLS.items():
            print(k, r, d)
    elif cmd == "search":
        q = a[1]
        if "--dict" in a:
            k = a[a.index("--dict") + 1]
            search(q, [k], OTHER[k][0]); return
        vols = [int(a[a.index("--vol") + 1])] if "--vol" in a else list(range(1, 8))
        (search_local if "--local" in a else search)(q, vols)
    elif cmd == "page":
        v = int(a[1]) if a[1].isdigit() else a[1]
        leaf, out = int(a[2]), a[3]
        box = tuple(int(x) for x in a[a.index("--box") + 1].split(",")) if "--box" in a else None
        pad = int(a[a.index("--pad") + 1]) if "--pad" in a else 350
        page(v, leaf, out, box, pad)
    elif cmd == "head":
        v = int(a[1]) if a[1].isdigit() else a[1]
        frac = float(a[a.index("--frac") + 1]) if "--frac" in a else 0.07
        head(v, int(a[2]), a[3], frac)
    elif cmd == "mw":
        mw(a[1], int(a[2]) if len(a) > 2 else 6)
    elif cmd == "leaves":
        v = int(a[1]) if a[1].isdigit() else a[1]
        print(leafcount(v))
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
