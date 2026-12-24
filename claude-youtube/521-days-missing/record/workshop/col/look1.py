"""look1.py OUT.jpg PICTURE TONEID|'JSON'   one finished picture as the film shows it, 1920x1080"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, "tools"); import cv2, numpy as np, tone as T
out, p, k = sys.argv[1:4]; tb = json.load(open("design/edit/tones.json")); t = tb.get(k) if not k.startswith("{") else json.loads(k)
GRADE = eval("(" + open("scenes/shoot.py").read().split("GRADE = (", 1)[1].split("COLD_GRADE", 1)[0].strip())
im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB); im = T.apply(im, t, .5, 1.) if t else im
with tempfile.TemporaryDirectory() as d:
    cv2.imwrite(d + "/a.png", cv2.cvtColor(im, cv2.COLOR_RGB2BGR)); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", d + "/a.png", "-vf", GRADE, d + "/b.png"], check=True); g = cv2.imread(d + "/b.png")
l = cv2.cvtColor(g, cv2.COLOR_BGR2GRAY); print(out, f"{l.mean():.0f}/{np.percentile(l,90):.0f}/{np.percentile(l,99):.0f}"); cv2.imwrite(out, g, [1, 93])
