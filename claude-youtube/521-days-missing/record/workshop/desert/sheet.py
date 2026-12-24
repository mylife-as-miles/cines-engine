"""sheet.py out.jpg img1 img2 ... : a 2-column contact sheet with file names."""
import sys
from PIL import Image, ImageDraw
out, paths = sys.argv[1], sys.argv[2:]
ims = [Image.open(p).convert("RGB") for p in paths]
w, h = ims[0].size
cols = 2 if len(ims) > 1 else 1
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (w * cols, h * rows), (20, 20, 20))
for i, (im, p) in enumerate(zip(ims, paths)):
    x, y = (i % cols) * w, (i // cols) * h
    sheet.paste(im.resize((w, h)), (x, y))
    ImageDraw.Draw(sheet).text((x + 8, y + 6), p.split("/")[-1], fill=(255, 255, 0))
sheet.save(out, quality=88)
print(out, sheet.size)
