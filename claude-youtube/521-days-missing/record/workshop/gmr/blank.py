"""The screen plate with its monitor face set back to neutral white, for tools/composite.py (it multiplies the panel into the face)."""
import sys, json, shutil, subprocess, re, numpy as np
from PIL import Image, ImageDraw
src, cj, dst = sys.argv[1:4]
im = Image.open(src).convert("RGB"); W, H = im.size
j = json.load(open(cj)); c = j["corners"] if "corners" in j else j
r = j.get("resolution", [W, H]); k = W / r[0]
P = [tuple(v * k for v in c[n]) for n in ("top_left", "top_right", "bottom_right", "bottom_left")]
SS = 8; x0, y0 = int(min(p[0] for p in P)) - 4, int(min(p[1] for p in P)) - 4; x1, y1 = int(max(p[0] for p in P)) + 5, int(max(p[1] for p in P)) + 5
m = Image.new("L", ((x1 - x0) * SS, (y1 - y0) * SS), 0)
ImageDraw.Draw(m).polygon([((x - x0) * SS, (y - y0) * SS) for x, y in P], fill=255)
m = np.asarray(m.resize((x1 - x0, y1 - y0), Image.BOX)).astype(float)[..., None] / 255
a = np.asarray(im).astype(float).copy(); a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - m) + np.array([183.0] * 3) * m      # 183: the level of the face in final_screen.png
Image.fromarray(a.round().astype(np.uint8)).save(dst)
G = re.search(r'^GRADE = (.*?)^\S', open("/home/user/cines-engine/claude-youtube/521-days-missing/scenes/shoot.py").read() , re.S | re.M)
ns = {}; exec("GRADE = " + G.group(1), ns)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", dst, "-vf", ns["GRADE"], dst.replace(".png", "_graded.png")], check=True)
print("wrote", dst, P)
