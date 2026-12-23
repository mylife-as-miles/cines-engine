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
{"at": [x, y], "r": [rx, ry], "fill": true}: the oval is filled smoothly from its own rim (a smudge on glass, a stray thing on a plain wall).
{"at": [x, y], "r": [rx, ry], "cap": [x, y], "keep": 0.08}: what is brighter in the oval than the place `cap` is brought down to that colour (skin that shines through hair).
{"lamp": [[[x, y], ...], ...], "r": [40, 190], "dim": [0.66, 0.56, 0.4], "glow": 0.5}: a lantern whose panes show the burnt-out wall behind them: the wall
around it is taken down where it is burnt out, the panes (corners given) are filled with lamplight and a small bloom lies over it.
{"hue": [120, 203], "box": [x0, y0, x1, y1], "mul": [0.45, 0.8, 1.22]}: what lies between these two hues (degrees) in the box, a sleeve, takes another colour.
{"wires": [[[x, y], ...], ...], "wipe": 4.5, "half": [0.9, 0.6], "mul": 0.5, "but": [[x0, y0, x1, y1]]}: power lines that came out as chains of white dots: `wipe` pixels
above and below each path are filled from the sky there (not in the boxes `but`), then each is drawn anew as one fine line `mul` times as bright as the sky.
{"wood": [x0, y0, x1, y1], "mul": 0.4, "back": "wide_amber0.back0.png", "slant": 6}: a post that is a bare bright cylinder: darker, with grain and cracks, its top cut unevenly
(what shows there comes from the second render without it); what stands in front of it (depth) stays as it is.
{"strip": [x0, x1], "dark": [y0, y1], "beside": [x2, x3], "clear": 1378}: an upright pale strip that a lit pane edge lays over the picture is taken off: how much
light it adds is read in each column in the dark rows, against the columns beside it; `clear` is where the soft edge of the bar in front ends.
{"panes": [[[x, y] * 4], ...], "off": "color_<cam>_dark.png", "blur": [90, 42], "gain": 0.5, "back": "<cam>.back0.png", "back_off": "<cam>_dark.back0.png"}: a lit window seen from
outside whose room shows as a cloudy flame: the light is taken apart from the picture with the lamp off, its part inside the panes is blurred until no texture and no edge is left, and all of it goes down to `gain`.
What stands before the glass stays in front; the second render without the grass gets the same light.
{"shape": [[x, y], ...], "tone": [0.008, 0.006, 0.005], "fold": 0.5, "rim": [-1, -1.2, 1.6, 3]}: a figure becomes a plain dark shape with this outline (a closed soft curve; linear colour), a little of its
folds left, a faint edge of light from the side (dx, dy, how much, how wide in px).
{"calm": [[[x, y], ...], ...], "keep": 0.2, "fine": 0.16, "wide": 14}: streaks and dirt inside these outlines go down to `keep`; joints, handles and lamps, stronger than `fine`, stay.
{"tail": [[[x, y] * 4], ...], "light": [0.25, 0.012, 0.008], "halo": 0.05}: tail lamps that are switched on, with a small halo.
"on": [x, y] with an oval: only on the thing at this point (told by its depth, "within" 0.15), not on what is behind it.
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
        if "hue" in t:                                              # cloth of one colour takes another
            q = cv2.cvtColor((im / 255).astype(np.float32), cv2.COLOR_BGR2HSV); a, b = t["hue"]; x0, y0, x1, y1 = t["box"]
            k = np.clip((q[..., 0] - a) / 14, 0, 1) * np.clip((b - q[..., 0]) / 8, 0, 1) * np.clip((q[..., 1] - .12) / .12, 0, 1) * ((xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1))
            if "sat" in t: k = k * np.clip((q[..., 1] - t["sat"][0]) / t["sat"][1], 0, 1)
            k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.5)[..., None]; new = ((im / 255) ** 2.2 @ np.float32([.07, .72, .21]))[..., None] * np.float32(t["to"])[::-1] if "to" in t else None
            im = im * (1 - k) + (np.clip(new, 0, 1) ** (1 / 2.2) * 255 if "to" in t else np.clip(im * np.float32(t["mul"])[::-1], 0, 255)) * k; im = im.astype(np.float32); continue
        if "shape" in t or "calm" in t or "tail" in t:
            soft = lambda q, b: cv2.GaussianBlur(cv2.fillPoly(np.zeros((h, w), np.uint8), [np.int32(np.round((np.float32(q) - .5) * 256))], 255, cv2.LINE_AA, 8).astype(np.float32) / 255, (0, 0), b)[..., None]; lin = (im / 255) ** 2.2
            if "shape" in t:                                        # a person who must stay a dark outline
                q = np.float32(t["shape"]); n = len(q); u = np.linspace(0, 1, 12, endpoint=False)[:, None]; a, b, c, d = (np.roll(q, k, 0)[:, None] for k in (1, 0, -1, -2))
                q = (.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)).reshape(-1, 2); m = soft(q, .7); y1 = lin @ np.float32([.07, .72, .21])
                part = lambda b: cv2.GaussianBlur(y1 * m[..., 0], (0, 0), b) / np.maximum(cv2.GaussianBlur(m[..., 0], (0, 0), b), .02); y1 = np.clip(part(1.3) / np.maximum(part(9), 1e-5), .4, 1.7); dx, dy, much, wide = t.get("rim", [-1, -1.2, 1.6, 3]); e = cv2.GaussianBlur(m[..., 0], (0, 0), wide)
                rim = np.clip(-(cv2.Sobel(e, cv2.CV_32F, 1, 0, scale=.125) * -dx + cv2.Sobel(e, cv2.CV_32F, 0, 1, scale=.125) * -dy) * -2.2 * wide / np.hypot(dx, dy), 0, 1)
                k = (1 + t.get("fold", .5) * (y1 - 1)) * (1 + much * rim); lin = lin * (1 - m) + m * np.float32(t["tone"])[::-1] * k[..., None]
            if "calm" in t:                                         # dirt on paint
                for q in t["calm"]:                                 # a guided filter that sees only the paint
                    q = np.float32(q); x0, y0 = np.maximum(q.min(0).astype(int) - 60, 0); x1, y1 = q.max(0).astype(int) + 60; v = np.log(lin[y0:y1, x0:x1] + 2e-3).astype(np.float32); f = v; m = soft(q, .8)[y0:y1, x0:x1]; r = t.get("wide", 14)
                    box = lambda a: cv2.GaussianBlur(a * m, (0, 0), r).reshape(a.shape) / np.maximum(cv2.GaussianBlur(m, (0, 0), r), 1e-3)[..., None]
                    for _ in range(2): mean = box(f); var = np.maximum(box(f * f) - mean ** 2, 0); k = var / (var + t.get("fine", .16) ** 2); f = box(k) * f + box((1 - k) * mean)
                    lin[y0:y1, x0:x1] = np.maximum(np.exp(v + soft(q, 1.5)[y0:y1, x0:x1] * (1 - t.get("keep", .2)) * (f - v)) - 2e-3, 0)
            if "tail" in t:                                         # tail lamps on
                m = sum(soft(q, 1.0) for q in t["tail"]); c = np.float32(t.get("light", [.25, .012, .008]))[::-1]; y1 = lin.max(-1, keepdims=True); y1 = y1 / max(np.percentile(y1[m > .9], 60), 1e-5)
                core = m * (.3 + .9 * cv2.GaussianBlur(m[..., 0], (0, 0), 11)[..., None] ** 3) * np.clip(.7 + .3 * y1, .6, 1.15); lin = lin * (1 - .6 * m) + core * c
                for b, g in ((5, 1), (16, .8), (46, .6)): lin = lin + t.get("halo", .05) * g * cv2.GaussianBlur(core, (0, 0), b)[..., None] * c * (1 - m)
            im = (np.clip(lin, 0, 1) ** (1 / 2.2) * 255).astype(np.float32); continue
        if "panes" in t:                                            # one even lamp behind a dirty pane instead of a cloud of flames
            g22 = lambda f: (cv2.imread(str(pic.with_name(f))).astype(np.float32) / 255) ** 2.2; off = g22(t["off"]); amber = np.maximum((im / 255) ** 2.2 - off, 0); g = t.get("gain", .5)
            M = np.zeros((h, w), np.uint8)
            for q in t["panes"]: cv2.fillPoly(M, [np.int32(np.round((np.float32(q) - .5) * 256))], 255, cv2.LINE_AA, 8)
            M = M.astype(np.float32)[..., None] / 255; C = np.ones_like(M)
            if "back" in t:
                z, z0 = (np.load(pic.with_name(f"{n}.depth.npz"))["w"].astype(np.float32) for n in (cam, t["back"][:-4])); C = cv2.resize((np.abs(z - z0) < .006 * np.maximum(z0, 1e-6)).astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)[..., None]
            own = M * (C > .99); glow = 0
            for b, share in zip(t.get("blur", [90, 42]), t.get("mix", [.6, .4])): glow = glow + share * cv2.GaussianBlur(amber * own, (0, 0), b) / np.maximum(cv2.GaussianBlur(own, (0, 0), b), 1e-3)[..., None]
            im = (np.clip(off + g * (M * C * glow + (1 - M * C) * amber), 0, 1) ** (1 / 2.2) * 255).astype(np.float32)
            if "back" in t:
                b = pic.with_name(t["back"]); first = pic.with_name("." + t["back"][:-4] + ".untouched.png")
                if not first.exists(): first.write_bytes(b.read_bytes())
                o2 = g22(t["back_off"]); a2 = np.maximum(g22(first.name) - o2, 0); full = ((o2 + a2).max((1, 2)) > 0)[:, None, None]
                cv2.imwrite(str(b), np.where(full, np.clip(o2 + g * (M * glow + (1 - M) * a2), 0, 1) ** (1 / 2.2) * 255 + .5, 0).astype(np.uint8))
            continue
        if "strip" in t:                                            # the light of a pane edge that lies over a face
            x0, x1 = t["strip"]; y0, y1 = t["dark"]; a, b = t["beside"]; lin = (im / 255) ** 2.2; free = np.clip((np.arange(x0, x1) - x0) / max(t.get("clear", x1) - x0, 1), 0, 1)[:, None]
            add = np.maximum(np.median(lin[y0:y1, x0:x1], axis=0) - np.median(lin[y0:y1, a:b], axis=(0, 1)) * free, 0); add = cv2.GaussianBlur(add.reshape(1, -1, 3).astype(np.float32), (0, 0), sigmaX=1.2, sigmaY=.1)[0]
            lin[:, x0:x1] = np.maximum(lin[:, x0:x1] - t.get("share", 1) * add[None], .12 * lin[:, x0:x1]); im = (np.clip(lin, 0, 1) ** (1 / 2.2) * 255).astype(np.float32); continue
        if "wires" in t:                                            # power lines drawn anew: first all chains of dots go, then the lines come
            col = np.arange(w, dtype=np.float32); Y = [np.interp(col, *np.float32(p).T, left=np.nan, right=np.nan) for p in t["wires"]]; hit = np.zeros((h, w), bool)
            for v in Y: hit |= np.abs(yy - v[None]) <= t.get("wipe", 4.5)
            for x0, y0, x1, y1 in t.get("but", []): hit[y0:y1, x0:x1] = False
            g = (~hit).astype(np.float32); near = cv2.GaussianBlur(im * g[..., None], (0, 0), sigmaX=5, sigmaY=1.2) / np.maximum(cv2.GaussianBlur(g, (0, 0), sigmaX=5, sigmaY=1.2), .02)[..., None]
            for x in np.flatnonzero(hit.any(0)):
                q = np.flatnonzero(hit[:, x])
                for run in np.split(q, np.flatnonzero(np.diff(q) > 1) + 1):
                    a, b = max(run[0] - 1, 0), min(run[-1] + 1, h - 1); k = ((run - a) / max(b - a, 1))[:, None]; im[run, x] = near[b if run[0] == 0 else a, x] * (1 - k) + near[b, x] * k
            for v, p in zip(Y, t["wires"]):
                on = np.isfinite(v); v = np.interp(col, *np.float32(p).T); d = np.abs(yy - v[None]) / np.hypot(1, np.gradient(v))[None]; hw = np.interp(col, [p[0][0], p[-1][0]], t.get("half", [.9, .6]))
                im = im * (1 - np.clip(hw[None] + .5 - d, 0, 1) * on[None] * (1 - t.get("mul", .5)))[..., None]
            im = im.astype(np.float32); continue
        if "wood" in t:                                             # a bare cylinder becomes an old post
            x0, y0, x1, y1 = t["wood"]; n = x1 - x0; H = y1 - y0; r = np.random.default_rng(7); z = np.load(pic.with_name(f"{cam}.depth.npz"))["w"].astype(np.float32); z = cv2.resize(z, (w, h), interpolation=cv2.INTER_NEAREST)
            z0 = np.median(z[y0 + 20:y1, x0 + n // 3:x1 - n // 3]); own = (np.abs(z - z0) < .12 * abs(z0)) & (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1); k = cv2.GaussianBlur(own.astype(np.float32), (0, 0), .7)[..., None]
            up = lambda a: cv2.resize(a.astype(np.float32), (n, H), interpolation=cv2.INTER_CUBIC); tex = 1 + .13 * up(r.normal(size=(max(H // 110, 2), n // 3))) + .06 * up(r.normal(size=(max(H // 28, 2), n)))
            for c, to, f in ((.27, .8, .5), (.52, .45, .6), (.74, 1, .55)):   # cracks along the grain
                line = c * n + np.cumsum(r.normal(size=H)) * .12; tex *= 1 - (1 - f) * np.clip(1.3 - np.abs(np.arange(n)[None] - line[:, None]), 0, 1) * np.clip((to * H - np.arange(H)[:, None]) / 40, 0, 1)
            m = np.ones((h, w), np.float32); m[y0:y1, x0:x1] = np.clip(tex, .3, 1.6); im = im * (1 - k) + im * m[..., None] * np.float32(np.broadcast_to(t.get("mul", .4), 3))[::-1] * k
            if "back" in t:
                b = cv2.imread(str(pic.with_name(t["back"]))).astype(np.float32); top = y0 + 2 + t.get("slant", 6) * np.linspace(0, 1, n) + cv2.GaussianBlur(r.normal(size=(1, n)).astype(np.float32), (0, 0), 2)[0] * 3
                e = np.zeros((h, w), np.float32); e[:, x0 - 3:x1 + 3] = np.clip(np.pad(top, 3, mode="edge")[None] - yy[:, x0 - 3:x1 + 3] + .5, 0, 1); e[:y0 - 3] = 0; im = im * (1 - e[..., None]) + b * e[..., None]
            im = im.astype(np.float32); continue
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
        if "lamp" in t:
            P = [np.float32(q) for q in t["lamp"]]; cx, cy = np.concatenate(P).mean(0); r0, r1 = t.get("r", [40, 190]); k = np.clip((r1 - np.hypot(xx - cx, yy - cy)) / (r1 - r0), 0, 1)
            k = k * k * (3 - 2 * k) * np.clip((y - 120) / 90, 0, 1); lin = (im / 255) ** 2.2; m = np.zeros((h, w), np.uint8)
            lin *= 1 - k[..., None] * (1 - np.float32(t.get("dim", [.66, .56, .4]))[::-1])
            for q in P: cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
            m = m[..., None].astype(np.float32) / 255; tall = np.ptp(np.concatenate(P)[:, 1]); hot = np.exp(-((xx - cx) ** 2 + (yy - cy - .08 * tall) ** 2) / (2 * (.36 * tall) ** 2))[..., None]
            lin = lin * (1 - m) + m * (np.float32([1, .86, .58]) * (1 - hot) + np.float32([1, .985, .92]) * hot)[..., ::-1]
            for s, g in ((.32, .5), (1.1, .5), (3.2, .35)): lin = lin + t.get("glow", .5) * g * cv2.GaussianBlur(m, (0, 0), s * tall)[..., None] * np.float32([1, .8, .5])[::-1]
            im = np.clip(lin, 0, 1) ** (1 / 2.2) * 255; continue
        (cx, cy), (rx, ry), a = t["at"], t["r"], np.radians(t.get("rot", 0)); dx, dy = xx - cx, yy - cy
        d = np.hypot((dx * np.cos(a) + dy * np.sin(a)) / rx, (dy * np.cos(a) - dx * np.sin(a)) / ry)
        k = np.clip((1.25 - d) / .5, 0, 1); k = k * k * (3 - 2 * k)
        if "over" in t: k = k * np.clip((y - t["over"]) / 30, 0, 1)
        if "on" in t:                                               # only on the thing at this point, told by its depth
            z = cv2.resize(np.load(pic.with_name(f"{cam}.depth.npz"))["w"].astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST); z0 = z[int(t["on"][1]), int(t["on"][0])]
            k = k * cv2.GaussianBlur((np.abs(z - z0) < t.get("within", .15) * z0).astype(np.float32), (0, 0), .8)
        if "cap" in t:
            sx, sy = t["cap"]; s = im[sy - 5:sy + 6, sx - 5:sx + 6].mean((0, 1)); im -= k[..., None] * (1 - t.get("keep", .08)) * np.maximum(im - 1.15 * s, 0); continue
        if "fill" in t:
            x0, x1, y0, y1 = int(cx - 1.5 * max(rx, ry)), int(cx + 1.5 * max(rx, ry)) + 1, int(cy - 1.5 * max(rx, ry)), int(cy + 1.5 * max(rx, ry)) + 1; hole = (d[y0:y1, x0:x1] < 1.02)
            q = cv2.GaussianBlur(cv2.inpaint(np.clip(im[y0:y1, x0:x1], 0, 255).astype(np.uint8), hole.astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32), (0, 0), 1.5); keep_ = q.copy()
            for _ in range(900): q = np.where(hole[..., None], cv2.blur(q, (3, 3)), keep_)
            im[y0:y1, x0:x1] += np.clip((1.06 - d[y0:y1, x0:x1]) / .12, 0, 1)[..., None] * (q - im[y0:y1, x0:x1]); continue
        if "heal" in t:
            clean = cv2.warpAffine(im, np.float32([[1, 0, -t["heal"][0]], [0, 1, -t["heal"][1]]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            rim = ((d > .85) & (d < 1.25))[..., None]; clean *= (im * rim).sum((0, 1)) / np.maximum((clean * rim).sum((0, 1)), 1)
            im += k[..., None] * (clean - im); continue
        im *= 1 - k[..., None] * (1 - np.float32(np.broadcast_to(t["mul"], 3))[::-1])
    cv2.imwrite(str(pic), np.clip(im + .5, 0, 255).astype(np.uint8)); mark.touch()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(pic), "-vf", GRADE, str(pic.with_name(pic.stem + "_graded.png"))], check=True); mark.touch()
    print("touched", name, len(plan[name]), "places")
