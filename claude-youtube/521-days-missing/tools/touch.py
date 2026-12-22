"""Small touch-ups on a finished room picture, so a six-minute render is not made again for two bright eyes.

    python tools/touch.py stage/camera [...]        (no name: every picture in design/edit/touch.json that is there)

design/edit/touch.json: {"call_room/listen": [{"at": [x, y], "r": [rx, ry], "rot": deg, "mul": 0.6, "over": 85}]}
Inside each soft oval the picture is multiplied by `mul` (one number, or one per colour); with `over` only where it is
brighter than that luma. With "heal": [dx, dy] instead of "mul" the oval is filled from that many pixels away (a clean stretch
of the same cable over a kink), matched in brightness to what is around it.
{"hair": {"dark": 0.6, "tint": [1, 0.9, 0.78], "streak": [0.5, 1.4], "sheen": 0.1, "light": [1, 0.8, 0.5]}} gives the smooth sheet that a
render makes of strands its locks and its shine back, from <camera>.hair.png (scenes/hair_layer.py): all of the hair times `dark` and
`tint`, each lock between the two `streak` factors, and `sheen` of a lamp of colour `light`. "box": [x0, y0, x1, y1] (pixels) for one
head of several, "soft": pixels of blur on the layer for a head that is out of focus.
The untouched render is kept as .<camera>.untouched.png and is always the starting point, so the
tool can be run again; a picture rendered anew afterwards is taken as the new starting point. Then the film's grade.
"""
import json, re, subprocess, sys
from pathlib import Path
import cv2, numpy as np

ROOT = Path(__file__).resolve().parents[1]
GRADE = "".join(re.findall(r'"([^"]*)"', re.search(r"^GRADE = \((.*?)\)\n", (ROOT / "scenes/shoot.py").read_text(), re.S | re.M).group(1)))
plan = json.loads((ROOT / "design/edit/touch.json").read_text())
for name in sys.argv[1:] or plan:
    stage, cam = name.split("/"); pic = ROOT / f"out/stages/{stage}/color_{cam}.png"; keep = pic.with_name(f".{cam}.untouched.png"); mark = pic.with_name(f".{cam}.touched")
    if not pic.exists(): print("not there yet:", name); continue
    if not (mark.exists() and keep.exists() and mark.stat().st_mtime >= pic.stat().st_mtime): keep.write_bytes(pic.read_bytes())
    im = cv2.imread(str(keep)).astype(np.float32); h, w = im.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); y = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    for t in plan[name]:
        if "hair" in t:
            o = t["hair"]; a = cv2.imread(str(pic.with_name(f"{cam}.hair.png")), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535; assert a.shape[:2] == (h, w), a.shape
            if "soft" in o: a = cv2.GaussianBlur(a, (0, 0), o["soft"])
            if "box" in o: x0, y0, x1, y1 = o["box"]; a = a * ((xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1))[..., None]
            m, tone, shine = a[..., 2:3], a[..., 1:2] / np.maximum(a[..., 2:3], .02), a[..., :1]; lo, hi = np.percentile(tone[m > .9], [3, 97]); s0, s1 = o.get("streak", [.5, 1.4])
            lin = (im / 255) ** 2.2; k = np.clip((tone - lo) / (hi - lo), 0, 1); rgb = lambda c: np.float32(c)[::-1]
            lin = lin * (1 - m + m * o.get("dark", 1) * (s0 + (s1 - s0) * k) * rgb(o.get("tint", [1, 1, 1]))) + shine * o.get("sheen", 0) * rgb(o.get("light", [1, .8, .5]))
            im = np.clip(lin, 0, 1) ** (1 / 2.2) * 255; continue
        (cx, cy), (rx, ry), a = t["at"], t["r"], np.radians(t.get("rot", 0)); dx, dy = xx - cx, yy - cy
        d = np.hypot((dx * np.cos(a) + dy * np.sin(a)) / rx, (dy * np.cos(a) - dx * np.sin(a)) / ry)
        k = np.clip((1.25 - d) / .5, 0, 1); k = k * k * (3 - 2 * k)
        if "over" in t: k = k * np.clip((y - t["over"]) / 30, 0, 1)
        if "heal" in t:
            clean = cv2.warpAffine(im, np.float32([[1, 0, -t["heal"][0]], [0, 1, -t["heal"][1]]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            rim = ((d > .85) & (d < 1.25))[..., None]; clean *= (im * rim).sum((0, 1)) / np.maximum((clean * rim).sum((0, 1)), 1)
            im += k[..., None] * (clean - im); continue
        im *= 1 - k[..., None] * (1 - np.float32(np.broadcast_to(t["mul"], 3))[::-1])
    cv2.imwrite(str(pic), np.clip(im + .5, 0, 255).astype(np.uint8)); mark.touch()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(pic), "-vf", GRADE, str(pic.with_name(pic.stem + "_graded.png"))], check=True); mark.touch()
    print("touched", name, len(plan[name]), "places")
