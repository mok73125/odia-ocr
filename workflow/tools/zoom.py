# Magnify part of a page or line image for close reading.
# usage: python3 -I tools/zoom.py IMAGE OUT.png [x0 x1] [scale]
#   x0, x1 = horizontal fraction of the width to keep (e.g. 0 0.5 = left half); default whole width
#   scale default 3
# Example: python3 -I tools/zoom.py lines/p04-L07.png /tmp/z.png 0.5 1 4
import sys
from PIL import Image, ImageOps
src, out = sys.argv[1], sys.argv[2]
x0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
x1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
sc = float(sys.argv[5]) if len(sys.argv) > 5 else 3.0
im = Image.open(src).convert('L')
w, h = im.size
c = im.crop((int(w * x0), 0, int(w * x1), h))
c = ImageOps.autocontrast(c).resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
c.save(out)
print(out, c.size)
