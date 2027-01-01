"""What all moving graphics of this film share: the print (linear light to a picture, the same curve Blender's stills get), the
unseen television, and the writer that turns draw(t) into a clip. Linear HDR in, 8 bit sRGB out."""
import math
import re
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
import cv2
import numba as nb
import numpy as np

FPS = 24
START, BUDGET = time.time(), max(1200, float(os.environ.get("GFX_BUDGET", 1e9)))      # (never under 20 minutes: building a place again costs one or two) a clip stops (exit 3) after so many seconds and goes on in the next turn: gfx/long.sh


@nb.njit(parallel=True, fastmath=True, cache=True)
def _agx(a, k, sat, lift):
    """Blender's AgX, base contrast (the short form of the curve), then the film's print: blue-black shade, a touch of colour."""
    h, w = a.shape[:2]; o = np.empty((h, w, 3), np.float32)
    for i in nb.prange(h):
        for j in range(w):
            r, g, b = a[i, j, 0] * k, a[i, j, 1] * k, a[i, j, 2] * k
            p = (.842479062253094 * r + .0784335999999992 * g + .0792237451477643 * b, .0423282422610123 * r + .878468636469772 * g + .0791661274605434 * b, .0423756549057051 * r + .0784336 * g + .879142973793104 * b)
            q = [0.0, 0.0, 0.0]
            for c in range(3):
                x = (math.log2(max(p[c], 1.8e-4)) + 12.47393) / 16.5; x = min(max(x, 0.0), 1.0); y = x * x; z = y * y
                q[c] = 15.5 * z * y - 40.14 * z * x + 31.96 * z - 6.868 * y * x + .4298 * y + .1191 * x - .00232
            r = 1.19687900512017 * q[0] - .0980208811401368 * q[1] - .0990297440797205 * q[2]; g = -.0528968517574562 * q[0] + 1.15190312990417 * q[1] - .0989611768448433 * q[2]; b = -.0529716355144438 * q[0] - .0980434501171241 * q[1] + 1.15107367264116 * q[2]
            l = .2126 * r + .7152 * g + .0722 * b; r, g, b = l + (r - l) * sat, l + (g - l) * sat, l + (b - l) * sat; s = (1 - l) ** 3 * lift
            o[i, j, 0], o[i, j, 1], o[i, j, 2] = r + s * .25, g + s * .45, b + s
    return o


def bloom(a, amount, knee=.7, radii=(3, 11, 38, 120)):
    h, w = a.shape[:2]; k = h / 1080; s = cv2.resize(np.maximum(a - knee, 0) + .06 * a, (w // 2, h // 2), interpolation=cv2.INTER_AREA); b = 0
    for i, r in enumerate(radii):
        q = 2 ** i; z = cv2.resize(s, (w // 2 // q, h // 2 // q), interpolation=cv2.INTER_AREA); b = b + cv2.resize(cv2.GaussianBlur(z, (0, 0), max(.8, r * k / 2 / q)), (w, h), interpolation=cv2.INTER_LINEAR) * (1, .8, .6, .5)[i]
    return a + amount * b


_g = {}


def tone(a, sat=1.10, lift=.018, con=0.0):
    """The print's curve alone, without glow, corners and grain: linear light -> screen values 0..1."""
    o = _agx(np.ascontiguousarray(a, np.float32), 1.0, sat, lift); return o + con * (o - .40) * np.clip(4 * o * (1 - o), 0, 1) if con else o


def untone(rgb, n=24, **k):
    """Screen values 0..1 -> the light that tone(**k) turns into exactly those: for photographs and film pictures that must keep their own colours."""
    t = np.ascontiguousarray(rgb, np.float32); x = np.maximum(t, .003) ** 2.2 * 1.6
    for i in range(n): y = np.maximum(tone(x, **k), 0); x = np.clip(x * ((t + .006) / (y + .006)) ** 1.5, 1e-5, 60)
    return x


def finish(a, frame=0, ev=0.0, sat=1.10, lift=.018, glow=.10, vig=.26, grain=.013, con=0.0):
    """Light to print. `frame` seeds the grain; `con` steepens the middle of the curve (papers lighter, shade deeper)."""
    a = np.ascontiguousarray(np.maximum(a, 0), np.float32); a = bloom(a * 2.0 ** ev, glow) if glow else a * 2.0 ** ev; o = tone(a, sat, lift, con); h, w = o.shape[:2]
    if (h, w) not in _g:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = ((xx / w - .5) ** 2 * 1.15 + (yy / h - .5) ** 2) * 2; _g[h, w] = (1 - vig * d ** 1.15)[..., None]
    o *= _g[h, w]
    if grain:
        r = np.random.default_rng(frame * 7919 + 3); g = r.standard_normal((h, w), np.float32); g = .6 * g + .9 * cv2.GaussianBlur(g, (0, 0), .9 * h / 1080 + .25); l = o.mean(-1); o += (g * grain * (.35 + 1.3 * np.clip(l * (1 - l) * 4, 0, 1)) * .8)[..., None]
    return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)


def television(t, nx=4, ny=2, seed=11):
    """The colours of a screen's parts (row by row from the foot, linear, about 0..1.4) at time t: a programme nobody sees. It cuts every
    second or two; within a cut somebody crosses, a light swings. Blue, teal, a green white. Never a picture."""
    r = np.random.default_rng(seed); s = 0.0
    while True:
        d = r.choice([.55, .8, 1.3, 1.9, 2.6]) * r.uniform(.8, 1.2); hue = r.choice(5); key = r.uniform(.35, 1.25) if r.random() > .22 else r.uniform(.10, .22); ang, gr, px, vx, blob = r.uniform(0, 6.28), r.uniform(.2, .8), r.uniform(0, 1), r.uniform(-.5, .5), r.uniform(-.7, .9); f = r.uniform(.6, 2.2)
        if s + d > t: break
        s += d
    c = np.array([(.20, .46, 1.0), (.10, .30, .95), (.16, .62, .78), (.48, .78, 1.0), (.26, .38, .90)][hue]); u = t - s; x, y = np.meshgrid((np.arange(nx) + .5) / nx, (np.arange(ny) + .5) / ny)
    k = 1 + gr * (np.cos(ang) * (x - .5) + np.sin(ang) * (y - .5)) * 2 + blob * np.exp(-((x - px - vx * u) / .22) ** 2); k *= 1 + .07 * np.sin(6.28 * f * t) + .03 * np.sin(6.28 * 7.3 * t)
    return (np.clip(k, .05, 3).ravel()[:, None] * key * c[None]).astype(np.float32)


def ease(a, b, t): u = min(max((t - a) / (b - a), 0.0), 1.0); return u * u * (3 - 2 * u)


def film_grain(kept, picture, lit=1.0):
    """edit/grain.py's grain alone, as an ffmpeg filter: its strength is the one of scenes/shoot.py's GRADE. kept: the same grain for every turn of a clip."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "edit")); import grain
    if not kept.exists(): kept.write_text(grain.moving(re.findall(r"noise=alls=\d+:allf=u", (Path(__file__).resolve().parents[1] / "scenes/shoot.py").read_text())[0], "{seed}", grain.level(picture())).lstrip(",").replace("='255*(", "='(1-%.2f*clip((val-105)/45\\,0\\,1))*255*(" % (1 - lit)))      # lit: how much of it lies on a lit screen
    return kept.read_text()


def still(img, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True); cv2.imwrite(str(path), img[..., ::-1]); print("wrote", path, img.shape[1::-1], "mean luma %.0f" % (img @ np.array([.2126, .7152, .0722])).mean(), flush=True)


def clip(draw, seconds, path, size=(1280, 720), t0=0.0, part=12, vf=None, lit=1.0):
    """draw(t, w, h, frame) -> 8 bit RGB. Written in resumable parts, so a stopped job goes on where it was. vf: a grade (ffmpeg) for
    pictures that have not been printed yet ({seed} in it: another number for every part, so the grain never repeats). vf="grain": the picture is
    printed, only the film's own grain is missing (edit/grain.py, as strong as the stages' pictures have it)."""
    w, h = size; path = Path(path); tmp = Path(__file__).resolve().parents[1] / "out/gfx/parts" / f"{path.parent.name}_{path.stem}"; path.parent.mkdir(parents=True, exist_ok=True); tmp.mkdir(parents=True, exist_ok=True); n = round(seconds * FPS); names = []
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
    if vf == "grain": vf = film_grain(tmp / "grain.txt", lambda: draw(t0 + n // 2 / FPS, w, h, n // 2), lit)
    for a in range(0, n, part):
        f = tmp / f"p{a:05d}.mp4"; names.append(f)
        if f.exists(): continue
        if time.time() - START > BUDGET: print(f"{path.stem}: gives the machine back after {time.time() - START:.0f} s", flush=True); sys.exit(3)
        p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-vf", (vf.replace("{seed}", str(1000 + a)) + "," if vf else "") + "scale=out_color_matrix=bt709:out_range=tv", *enc, "-threads", "2", str(f) + ".tmp.mp4"], stdin=subprocess.PIPE)
        for i in range(a, min(a + part, n)): p.stdin.write(draw(t0 + i / FPS, w, h, i).tobytes())
        p.stdin.close(); assert p.wait() == 0; os.replace(str(f) + ".tmp.mp4", f); print(f"{path.stem} {min(a + part, n)}/{n}", flush=True)
    (tmp / "list.txt").write_text("".join(f"file '{f}'\n" for f in names)); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"), "-c", "copy", "-movflags", "+faststart", str(tmp / "whole.mp4")], check=True); os.replace(tmp / "whole.mp4", path)      # the film never sees half a clip
    done = tmp.with_name("done_" + tmp.name)                                                # the pieces stay until the clip is approved: finals.sh PIECES=a-b draws some of them anew
    if done.exists(): shutil.rmtree(done)
    os.replace(tmp, done); print("wrote", path, flush=True)
