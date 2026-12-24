"""sheet.py OUT.jpg COLS a.png b.png ...   pictures side by side, their names under them"""
import sys; from PIL import Image, ImageDraw
out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = [Image.open(f).convert("RGB") for f in files]; w, h = max(i.width for i in ims), max(i.height for i in ims); rows = -(-len(ims) // cols)
s = Image.new("RGB", (cols * w, rows * (h + 14)), (30, 30, 30)); d = ImageDraw.Draw(s)
for k, (f, i) in enumerate(zip(files, ims)): x, y = k % cols * w, k // cols * (h + 14); s.paste(i, (x, y)); d.text((x + 4, y + h + 1), f.split("/")[-1], fill=(220, 220, 220))
s.save(out, quality=92)
