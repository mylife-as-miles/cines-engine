"""What is on the phones: the lead's chat screen and the others drawn with it (gfx/chat/chat.html, our own design), picture by picture on the glass.

    Chat(e, "keys" | "days", cue)      cue: dots, msg = seconds of the shot at which the three dots and the message come (msg < 0: it is there already)
    Screen(e, mode, "answer=1.4", seconds, start)   any other mode of the page: a call that goes out, a lock screen; start = the shot's second at which it lights
    Film(e, picture_at, start)      a film that plays, lying on its side, with the thin line under it that shows how far it is

The pictures are made once with gfx/chat/render.js (1179x2535) and kept in out/gfx/parts/chat/. The glass has faint finger marks and dust: they show
only where the lamp's light is thrown back.
"""
import math
import subprocess
import sys
from pathlib import Path
import cv2
import numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import kit as K  # noqa: E402

ROOT, MM = K.P.ROOT, .001
WHITE = 1.36                                                                 # the screen's white, as the table's light counts: under 200 of 255 in the finished picture

LUT, TINT = 255 * (np.arange(256) / 255) ** 1.68, (.955, .985, 1.0)               # a screen's own contrast, a little cooler than the lamp


def pictures(mode, dots, msg):
    """The screen's pictures, 24 a second, until nothing moves any more."""
    if msg < 0: n, cue, name = 1, "dots=-9,msg=-8", f"{mode}_there"
    else: n, cue, name = math.ceil((msg + .75) * 24), f"dots={dots:.3f},msg={msg:.3f}", f"{mode}_{dots:.3f}_{msg:.3f}"
    d = ROOT / "out/gfx/parts/chat" / name; html = ROOT / "gfx/chat/chat.html"; f = [d / f"{i:05d}.png" for i in range(n)]
    if not all(q.exists() and q.stat().st_mtime > html.stat().st_mtime for q in f): subprocess.run(["node", str(ROOT / "gfx/chat/render.js"), "seq", mode, str(n), str(d), "--cue", cue, "--fps", "24"], check=True)
    return f


def frames(mode, cue, n):
    """n pictures, 24 a second, of another mode of the page."""
    d = ROOT / "out/gfx/parts/chat" / (mode + "_" + cue.replace(",", "_").replace("=", "")); f = [d / f"{i:05d}.png" for i in range(n)]
    if not all(q.exists() for q in f): subprocess.run(["node", str(ROOT / "gfx/chat/render.js"), "seq", mode, str(n), str(d), "--cue", cue, "--fps", "24"], check=True)
    return f


def marks(res=10):
    """Finger marks and dust on the glass: red = grease (0..1), green = dust. Most where thumbs write and wipe."""
    w, h = round(K.SCREEN[0] * res), round(K.SCREEN[1] * res); r = np.random.default_rng(8); y, x = np.mgrid[0:h, 0:w].astype(np.float32) / res; a = np.zeros((h, w), np.float32)
    soft = lambda s: (lambda q: (q - q.min()) / (q.max() - q.min()))(cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), s * res))
    for cx, cy, turn, k in ((49, 118, 24, .9), (45, 104, 32, .55), (53, 92, 18, .6), (17, 121, -28, .5), (24, 97, -18, .35), (38, 131, 6, .7), (30, 62, 12, .30), (50, 44, 22, .42), (19, 33, -14, .34)):
        t = math.radians(turn); u, v = (x - cx) * math.cos(t) + (y - cy) * math.sin(t), -(x - cx) * math.sin(t) + (y - cy) * math.cos(t); m = np.hypot(u / 6.2, v / 8.4); rim = np.clip((1 - m) / .30, 0, 1)
        ring = np.hypot(u / 1.0, (v + 1.5) / 1.35) + .9 * np.sin(u * .55 + cx) * np.clip(v / 9, -1, 1); a = np.maximum(a, k * rim * (.35 + .65 * (.5 + .5 * np.sin(ring * 6.283 / .52))) * (.45 + .55 * soft(1.6)))
    for x0, y0, x1, y1, wide, k in ((52, 126, 36, 66, 5.0, .36), (30, 128, 41, 78, 4.2, .26), (12, 60, 54, 49, 5.5, .24), (44, 30, 47, 88, 4.5, .22)):      # wiped
        d = np.array((x1 - x0, y1 - y0), float); L = np.hypot(*d); d /= L; s_, q = (x - x0) * d[0] + (y - y0) * d[1], -(x - x0) * d[1] + (y - y0) * d[0]; bend = q - 3.0 * np.sin(np.clip(s_ / L, 0, 1) * 3.1)
        lines = cv2.GaussianBlur(r.standard_normal((1, 4000)).astype(np.float32), (0, 0), 1.6)[0]; lines = .5 + .5 * np.clip(lines / lines.std() / 1.6, -1, 1); a = np.maximum(a, k * np.clip((wide - np.abs(bend)) / 1.8, 0, 1) * np.clip(s_ / 7, 0, 1) * np.clip((L - s_) / 16, 0, 1) * lines[np.clip((bend * 14 + 2000).astype(int), 0, 3999)])
    a = np.clip(a + .10 * soft(7) + .05 * soft(1.0), 0, 1); g = np.zeros((h, w), np.float32)
    for _ in range(150): cv2.circle(g, (int(r.integers(w)), int(r.integers(h))), 0 if r.random() < .8 else 1, float(r.uniform(.3, 1)), -1, cv2.LINE_AA)
    for _ in range(7): p = r.uniform((0, 0), (w, h)); t = r.uniform(0, 6.28); n = r.uniform(8, 26); q = np.array([[p[0] + math.cos(t + .9 * (i / 6) ** 2) * n * i / 6, p[1] + math.sin(t + .9 * (i / 6) ** 2) * n * i / 6] for i in range(7)]); cv2.polylines(g, [np.round(q).astype(np.int32)], False, .45, 1, cv2.LINE_AA)
    return (np.dstack([a, np.clip(g, 0, 1), a * 0]) * 255 + .5).astype(np.uint8)


class Chat:
    def __init__(s, e, mode, cue, wake=-9.0):
        s.set(e, pictures(mode, cue.get("dots", -9), cue["msg"]), wake); s.msg = cue["msg"]

    def set(s, e, f, wake, start=0.0, white=WHITE, curve=LUT, tint=TINT):
        s.e, s.f, s.wake, s.start, s.white, s.curve, s.tint, s.now, s.tx = e, f, wake, start, white, curve, tint, None, None
        if "glass_n" not in e.tx: e.tx["glass_n"] = e.tex(marks())

    def on(s, t): u = np.clip((t - s.wake) / .16, 0, 1); return float(u * u * (3 - 2 * u))

    def frame(s, t):
        """One screen picture for the whole of a film frame, wherever in the open shutter t is: or moving letters lie there twice."""
        return min(max(int(math.floor(math.floor(t * 24 + .5) - s.start * 24 + .5)), 0), len(s.f) - 1)

    def picture(s, t):
        i = s.frame(t)
        if i != s.now:
            q = cv2.imread(str(s.f[i])); a = np.stack([(s.curve * k + .5).astype(np.uint8)[q[..., 2 - j]] for j, k in enumerate(s.tint)], -1); s.now = i; s.mean = (np.where(a <= 10.31, a / 255 / 12.92, ((a / 255 + .055) / 1.055) ** 2.4)).reshape(-1, 3).mean(0)
            if s.tx: s.tx.release()
            s.tx = s.e.tex(np.ascontiguousarray(a), srgb=True)
        return s.tx

    def mat(s): return dict(kind=5, tex="none", tex2="glass_n", rough=.10, spec=.045, press=1.0)
    def live(s, t): return dict(tex=s.picture(t), glow=s.white * s.on(t))
    def light(s, M, t): s.picture(t); return dict(at=(M @ np.array([0, 0, 7.8 * MM, 1]))[:3], x=M[:3, 0] * K.SCREEN[0] * MM, y=M[:3, 1] * K.SCREEN[1] * MM, normal=M[:3, 2], rgb=s.mean * s.white * s.on(t), live=True)


class Screen(Chat):
    """A dark screen with light signs on it: its own curve is softer than the chat's, so the ground does not sink into the black edge."""
    def __init__(s, e, mode, cue, seconds, start=0.0, white=1.55): s.set(e, frames(mode, cue, math.ceil(seconds * 24) + 1), start, start, white, 255 * (np.arange(256) / 255) ** 1.12, (1.0, 1.0, 1.0))


class Film(Chat):
    """A film on the glass: its picture comes from at(seconds) -> BGR bytes; over it lie a pause sign, the line and the bar at the edge."""
    def __init__(s, e, at, start, long=600, seconds=6, white=1.0): s.set(e, frames("film", f"from=0.0,long={long}", math.ceil(seconds * 24) + 1), start, start, white); s.at = at

    def picture(s, t):
        i = s.frame(t)
        if i != s.now:
            over = np.rot90(cv2.resize(cv2.imread(str(s.f[i])), (528, 1136), interpolation=cv2.INTER_AREA)).astype(np.float32) / 255; a = s.at(i / 24); H, W = a.shape[:2]; w, h = 1136, 528; k = w / h
            a = a[:, round((W - H * k) / 2):round((W + H * k) / 2)] if W / H > k else a[round((H - W / k) / 2):round((H + W / k) / 2)]; a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
            a = a * (1 - .55 * np.clip((y - .62) / .38, 0, 1) ** 1.5); a = a * (1 - over) + over * .93; a = np.ascontiguousarray((np.rot90(a, 3)[..., ::-1] * 255 + .5).astype(np.uint8)); s.now = i; s.mean = ((a / 255.) ** 2.2).reshape(-1, 3).mean(0)
            if s.tx: s.tx.release()
            s.tx = s.e.tex(a, srgb=True)
        return s.tx
