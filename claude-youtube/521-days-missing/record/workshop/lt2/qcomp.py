"""Lay the drone picture over the town preview (old drone patched out), grade it as shoot.py does, cut a detail and a phone size."""
import re, subprocess, sys, os
import numpy as np
from PIL import Image
S, RT = os.environ["S"], os.environ["ROOT"]
O = RT + "/out/stages/lake_town/"
src, tag = sys.argv[1], sys.argv[2]
town = sys.argv[3] if len(sys.argv) > 3 else None
if town:
    im = Image.open(town).convert("RGB").resize((1920, 1080), Image.LANCZOS)
else:
    im = Image.open(O + "c2_drone.png").convert("RGB")
    a = np.array(im); x0, y0, x1, y1 = 485, 292, 700, 400                                  # the old drone: covered with the town 235 px to its left
    im.paste(im.crop((x0 - 235, y0 + 6, x1 - 235, y1 + 6)), (x0, y0)); im = im.resize((1920, 1080), Image.LANCZOS)
q = Image.open(src); print(q.mode, q.size, "alpha max", np.array(q)[..., 3].max(), "covered px", int((np.array(q)[..., 3] > 0).sum()))
im = im.convert("RGBA"); im.alpha_composite(q); im = im.convert("RGB"); p = f"{S}/q_{tag}_comp.png"; im.save(p)
GR = eval(re.search(r"^GRADE = (\(.*?\))$", open(RT + "/scenes/shoot.py").read(), re.S | re.M).group(1))
gp = f"{S}/q_{tag}_graded.png"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", GR, gp], check=True)
g = Image.open(gp).convert("RGB")
g.crop((890, 520, 1410, 850)).resize((1560, 990), Image.LANCZOS).save(f"{S}/q_{tag}_detail.png")
ph = g.resize((640, 360), Image.LANCZOS); ph.resize((1280, 720), Image.LANCZOS).save(f"{S}/q_{tag}_phone.png")
A = np.array(q).astype(float); G = np.array(g).astype(float) @ (0.2126, 0.7152, 0.0722)
al = A[..., 3] / 255
print("body luma graded: p10 %.0f p50 %.0f p90 %.0f p99 %.0f" % tuple(np.percentile(G[al > 0.98], (10, 50, 90, 99))), "| town round it p50 %.0f" % np.percentile(G[520:850, 890:1410][al[520:850, 890:1410] < 0.01], 50))
