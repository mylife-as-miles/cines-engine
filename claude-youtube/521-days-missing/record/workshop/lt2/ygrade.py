"""grade like shoot.py: ygrade.py in.png [in.png ...] -> in_g.png, with its brightness"""
import os, re, subprocess, sys
import numpy as np
from PIL import Image
RT = os.environ["ROOT"]
GR = eval(re.search(r"^GRADE = (\(.*?\))$", open(RT + "/scenes/shoot.py").read(), re.S | re.M).group(1))
for p in sys.argv[1:]:
    q = p.replace(".png", "_g.png"); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", GR, q], check=True)
    a = np.asarray(Image.open(q).convert("RGB")).astype(float); l = a @ (0.2126, 0.7152, 0.0722)
    print(os.path.basename(q), a.shape[1], "x", a.shape[0], "mean %.0f median %.0f p90 %.0f p99 %.0f max %.0f" % (l.mean(), np.median(l), np.percentile(l, 90), np.percentile(l, 99), l.max()), "mean rgb", a.mean((0, 1)).round().astype(int))
