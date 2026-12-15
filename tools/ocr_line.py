#!/usr/bin/env python3
"""Read one printed line of Odia with the Artha Koili (1957) Tesseract model.

usage:  python3 tools/ocr_line.py LINE.png [LINE2.png ...] [--no-trim] [--psm 7]

- Input must be ONE text line per image (crop lines first; see README.md).
- By default the line image is trimmed to its own text band (tools/trim_crop.py),
  because the model was trained on trimmed images. --no-trim reads it as given.
- ASCII '|' and '||' in Tesseract's output are mapped to the danda and double danda.
- Needs: the `tesseract` program (5.x), and `pip install opencv-python-headless numpy`.
"""
import argparse, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODEL_DIR = os.path.join(ROOT, "model")
MODEL = "final6_trim2400"


def read_line(path, trim=True, psm="7"):
    src = path
    tmp = None
    if trim:
        import cv2
        sys.path.insert(0, HERE)
        from trim_crop import trim as trim_band
        im = cv2.imread(path, 0)
        if im is None:
            raise SystemExit(f"cannot read image: {path}")
        fd, tmp = tempfile.mkstemp(suffix=".png")
        os.close(fd)
        cv2.imwrite(tmp, trim_band(im))
        src = tmp
    try:
        out = subprocess.run(
            ["tesseract", src, "-", "--psm", psm, "--tessdata-dir", MODEL_DIR, "-l", MODEL],
            capture_output=True, text=True, check=True,
        ).stdout
    finally:
        if tmp:
            os.remove(tmp)
    text = " ".join(out.split())
    return text.replace("||", "॥").replace("|", "।")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+")
    ap.add_argument("--no-trim", action="store_true", help="do not trim the line image first")
    ap.add_argument("--psm", default="7", help="Tesseract page segmentation mode (default 7 = one line)")
    a = ap.parse_args()
    for p in a.images:
        print(f"{os.path.basename(p)}\t{read_line(p, trim=not a.no_trim, psm=a.psm)}")


if __name__ == "__main__":
    main()
