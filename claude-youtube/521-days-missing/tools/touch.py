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
{"haze": 0.6, "box": [x0, y0, x1, y1], "gain": 1.3} takes a share of the smooth veil away that a lamp's haze lays over a figure (estimated for
each row from the darkest parts of the box) and gives the rest its brightness back.
{"ring": 90, "over": 5}: within that many pixels of a figure, whatever differs from the second render without the figure (single hairs, a soft
edge) is replaced by it, so that nothing of the figure stays on the wall when the camera moves (tools/dolly.py). The outline itself ("from" 2.5 pixels) is left as it is. Needs the depth passes.
{"line": [x0, y0, x1, y1], "half": [w0, w1], "heal": [dx, dy], "core": 1.5, "mul": 0.4}: a band along a line (a joint in the concrete that came out as a black bar with
a white edge) is filled from beside it and drawn anew as a thin soft line of `core` pixels to each side, `mul` times as bright.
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
        if "ring" in t:                                             # loose hair that the depth does not know would stay behind when the camera moves
            sys.path.insert(0, str(ROOT / "tools")); import dolly as D
            z = D.depth(pic.parent, cam); got = D.back(pic.parent, cam, z)
            if got is None: print("no second render yet:", name); continue
            bp, bz, bs = got; W, wb = D.inv(z), D.inv(bz); fig = (bs > 0) & (W * bs > 1); fit = lambda a: cv2.resize(a.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST) > 0
            same = fit((bz > 0) & ~fig & (np.abs(W - wb) < .012 * np.maximum(W, wb))); b = cv2.cvtColor(bp, cv2.COLOR_RGB2BGR).astype(np.float32)
            d = cv2.distanceTransform((~fit(fig)).astype(np.uint8), cv2.DIST_L2, 5); g = (same & (d > 16)).astype(np.float32)
            off = cv2.GaussianBlur((im - b) * g[..., None], (0, 0), 20) / np.maximum(cv2.GaussianBlur(g, (0, 0), 20), .02)[..., None]; b += np.clip(off, -20, 20)
            e = cv2.dilate(np.abs(cv2.GaussianBlur(im - b, (0, 0), .8)).max(2), np.ones((5, 5), np.uint8)); lim = t.get("over", 5)
            k = cv2.GaussianBlur((same & (d < t["ring"]) & (e > lim)).astype(np.float32), (0, 0), 1.2) * same * np.clip((d - t.get("from", 2.5)) / 2.5, 0, 1)
            print("ring", name, int((k > .5).sum()), "pixels"); im += k[..., None] * (b - im); continue
        if "haze" in t:                                             # a lamp's haze that lies on a figure like a veil: its smooth part is taken away
            x0, y0, x1, y1 = t["box"]; f = t.get("soft", 12); lin = (im / 255) ** 2.2; row = np.zeros((h, 3), np.float32); r = t.get("win", 60)
            for q in range(y0, y1): row[q] = np.percentile(lin[max(0, q - r):q + r, x0:x1].reshape(-1, 3)[::7], 4, axis=0)
            row[:y0], row[y1:] = row[y0], row[y1 - 1]; row = cv2.GaussianBlur(row.reshape(h, 1, 3), (1, 2 * int(r * 1.4) + 1), sigmaX=.1, sigmaY=r * .7).reshape(h, 3)
            k = np.clip(np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, y1 - yy)) / f + 1, 0, 1)[..., None]
            lin = lin * (1 - k) + k * np.maximum(lin - t["haze"] * row[:, None], 0) * np.float32(np.broadcast_to(t.get("gain", 1), 3))[::-1]
            im = np.clip(lin, 0, 1) ** (1 / 2.2) * 255; continue
        if "line" in t:
            x0, y0, x1, y1 = t["line"]; L = np.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
            u, v = (xx - x0) * ux + (yy - y0) * uy, np.abs((yy - y0) * ux - (xx - x0) * uy); hw = np.interp(u, [0, L], t["half"]).astype(np.float32); on = np.clip(np.minimum(u, L - u) + .5, 0, 1)
            src = cv2.warpAffine(im, np.float32([[1, 0, -t["heal"][0]], [0, 1, -t["heal"][1]]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            k = (np.clip(hw + .5 - v, 0, 1) * on)[..., None]; im = im + k * (src - im); c = (np.clip(t.get("core", 1.5) + .8 - v, 0, 1) * on)[..., None]; im = im * (1 - c * (1 - t.get("mul", .4))); continue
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
