import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont
v, dur = sys.argv[1], float(sys.argv[2])
cuts = [float(x) for x in open(f"analysis/{v}_cuts.txt") if x.strip()]
frames = [(0.5, None)] + [(t, f"analysis/{v}/cut_{i+1:04d}.jpg") for i, t in enumerate(cuts)]
# extra frames inside long shots, every 6 s
b = [0.0] + cuts + [dur]
os.makedirs(f"analysis/{v}/extra", exist_ok=True)
for i in range(len(b) - 1):
    t = b[i] + 6
    while t < b[i+1] - 1.5:
        frames.append((t, None)); t += 6
frames.sort()
out = []
for t, p in frames:
    if p is None:
        p = f"analysis/{v}/extra/t{t:08.2f}.jpg"
        if not os.path.exists(p):
            subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", f"refs/{v}.mp4", "-frames:v", "1", "-vf", "scale=384:-2", "-q:v", "4", p], check=True)
    out.append((t, p, p.endswith(tuple(f"cut_{i:04d}.jpg" for i in range(1)) ) ))
try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
except Exception: font = ImageFont.load_default()
cols, rows = 5, 6
w, h = Image.open(out[1][1]).size
for s in range(0, len(out), cols*rows):
    sheet = Image.new("RGB", (cols*w, rows*(h+20)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for k, (t, p, _) in enumerate(out[s:s+cols*rows]):
        x, y = (k % cols)*w, (k // cols)*(h+20)
        sheet.paste(Image.open(p).convert("RGB"), (x, y+20))
        tag = "CUT " if "/cut_" in p else ""
        d.text((x+4, y+2), f"{tag}{int(t//60)}:{t%60:04.1f}", fill=(255, 220, 80) if tag else (170, 170, 170), font=font)
    sheet.save(f"analysis/{v}_sheet_{s//(cols*rows)+1:02d}.jpg", quality=80)
print(v, len(out), "frames,", (len(out)+cols*rows-1)//(cols*rows), "sheets")
