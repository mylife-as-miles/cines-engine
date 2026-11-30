# usage: python3 -I tools/thumbs/tighten.py <cut-out.png> <out.png>
# Pull a cut-out's matte in by ~2 px and feather it, so no ring of the old background is left round her hair.
import sys
from PIL import Image, ImageFilter
im = Image.open(sys.argv[1]).convert('RGBA'); r, g, b, a = im.split()
n = int(sys.argv[3]) if len(sys.argv) > 3 else 5   # MinFilter size: 5 pulls in ~2 px
a = a.filter(ImageFilter.MinFilter(n)).filter(ImageFilter.GaussianBlur(1.4))
Image.merge('RGBA', (r, g, b, a)).save(sys.argv[2])
