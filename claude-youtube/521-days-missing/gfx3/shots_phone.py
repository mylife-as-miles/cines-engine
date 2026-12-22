"""The second phone, v2-05-03 and v2-05-04 as one move: "It had no cellular service. To get online, she needed Wi-Fi."
The rule: the blanket is lit by exactly what the phone has. Four bars stand up on the glass and light the wool; one after the other
they empty and the room goes dark with them. Then one point of orange, and every arc of the Wi-Fi mark sends a ring of light out
over the weave. No words, no brand, no interface."""
import json
import cv2
import moderngl
import numpy as np
from gl import FPS, HERE, QUAD, Track, bloom, cl, io, mixf, out, ss

ROOT = HERE.parent
DIR = ROOT / "out/stages/basement_room"
START = {"v2-05-03": 0.0, "v2-05-04": 50 / FPS}            # the second shot goes on where the first one stops


def bump(t, a, up=.05, down=.18): return 0.0 if t < a else ss(0, up, t - a) * np.exp(-max(0, t - a - up) / down)
def spring(t, a, d=.30, over=.16):
    u = (t - a) / d
    return 0.0 if u <= 0 else 1 - np.exp(-5.2 * u) * np.cos(2 * np.pi * u * 1.05) * (1 + over)


def pose(j):
    """The plates' camera in the display's own space (metres), from its corners and their depth."""
    W, H = j["resolution"]; f = j["lens_mm"] / j["sensor_mm"] * W; c, z = j["corners"], j["depth_m"]
    P = {k: np.array([(c[k][0] - W / 2) / f * z[k], (H / 2 - c[k][1]) / f * z[k], -z[k]]) for k in c}
    O = sum(P.values()) / 4; X = (P["top_right"] + P["bottom_right"] - P["top_left"] - P["bottom_left"]) / 2; Y = (P["top_left"] + P["top_right"] - P["bottom_left"] - P["bottom_right"]) / 2
    hs = (np.linalg.norm(X) / 2, np.linalg.norm(Y) / 2); X = X / np.linalg.norm(X); Y = Y - X * (Y @ X); Y /= np.linalg.norm(Y); R = np.stack([X, Y, np.cross(X, Y)], 1)
    return dict(eye=-R.T @ O, f=R.T @ [0, 0, -1.], r=R.T @ [1., 0, 0], u=R.T @ [0, 1., 0], lens=2 * j["lens_mm"] / j["sensor_mm"] * W / H, asp=W / H, hs=hs)


def look(at, dist, head, pitch, roll=0.0):
    a, b, r = np.radians([head, pitch, roll]); f = np.array([np.sin(a) * np.cos(b), np.cos(a) * np.cos(b), -np.sin(b)]); rt = np.array([np.cos(a), -np.sin(a), 0.]); u = np.cross(rt, f)
    return np.asarray(at, float) - f * dist, f, rt * np.cos(r) + u * np.sin(r), u * np.cos(r) - rt * np.sin(r)


def make(shot, g, dur):
    close = (DIR / "color_phone_close_dark_graded.png").exists(); n = "phone_close" if close else "phone"
    rd = lambda k: cv2.imread(str(DIR / f"color_{n}_{k}_graded.png"))[..., ::-1]
    D, S = rd("dark"), rd("signal")
    if (DIR / f"color_{n}_on_graded.png").exists(): W = rd("on")
    else:                                                                           # stand-in until the white one is rendered
        l = lambda a: (a / 255.) ** 2.2; e = np.maximum(l(S) - l(D), 0).max(-1, keepdims=True) * np.array([.55, .72, .9]); W = (np.clip(l(D) + e, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
    T = {k: g.tex(np.ascontiguousarray(v), aniso=16.0) for k, v in (("pDark", D), ("pOn", W), ("pSig", S))}
    p = pose(json.loads((DIR / f"color_{n}_dark.corners.json").read_text())); prog = g.prog(QUAD, (HERE / "shaders/phone.glsl").read_text()); q = g.quad(prog); asp = g.w / g.h
    # our camera: starts low and near among the bars, sinks a little as they die, and draws back to the plates' own frame as the rings go out
    f = p["f"]; head, pitch = np.degrees(np.arctan2(f[0], f[1])), np.degrees(np.arcsin(-f[2])); at0 = p["eye"] + f * (-p["eye"][2] / f[2]); d0 = np.linalg.norm(p["eye"] - at0)
    if not close: head, pitch, at0, d0 = 24., 38., np.array([.01, .035, 0.]), .50
    near = np.array([0., .010, .016])
    A = Track((0, tuple(mixf(at0, near, .92))), (1.6, tuple(mixf(at0, near, .80))), (2.9, tuple(mixf(at0, near, .86))), (4.7, tuple(at0)))
    Z = Track((0, np.log(d0 * .50)), (1.6, np.log(d0 * .62)), (3.2, np.log(d0 * .54)), (3.75, np.log(d0 * .70)), (4.7, np.log(d0 * .985)))
    H = Track((0, -13.), (2.2, 3.), (3.4, 7.), (4.7, 0.)); V = Track((0, -11.), (2.4, -6.), (4.7, 0.)); X = [-.0255, -.0085, .0085, .0255]; HT = [.0150, .0265, .0380, .0495]
    die = [.98, .74, .50, .28]                                                       # the tallest goes out on "no", the last one before "service"

    def draw(fbo, t, jit):
        fbo.use(); g.c.disable(moderngl.DEPTH_TEST | moderngl.BLEND)
        eye, fw, rt, up = look(A(t), float(np.exp(Z(t))), head + H(t), pitch + V(t)); fw = fw + (rt * jit[0] * asp + up * jit[1]) / p["lens"]
        gx = rt[:2] / np.linalg.norm(rt[:2]); bars, lit = [], 0.
        fold = io((t - 1.92) / .46, 2.2)
        for i in range(4):
            h = HT[i] * (spring(t, -.10 + .055 * i) if t < 1.7 else 1) * (1 - fold); try_ = .55 * bump(t, 1.16 + .11 * (i == 1), .03, .07) * (i < 2)
            e = cl(ss(-.06 + .055 * i, .10 + .055 * i, t) * (1 - io((t - die[i]) / .17, 2)) * (1 - .30 * bump(t, die[i] - .09, .02, .03))) + try_
            bars.append((max(h, 0), cl(e), (.30 + .55 * cl(e)) * (1 - ss(.7, 1, fold)), X[i] * (1 - .96 * fold))); lit += cl(e) * (.7 + .2 * i)
        dot = ss(.75, 1, fold); warm = ss(3.02, 3.36, t); beat = 1 + .55 * bump(t, 2.36) + .45 * bump(t, 2.62) + .35 * bump(t, 2.88) + .9 * bump(t, 3.42, .05, .25)
        hot = [3.46, 3.60, 3.73]; arcs = [out((t - a) / .20, 2.6) for a in hot]; R = []
        for a, s, c, v in ((2.36, .95, 0., .24), (2.62, .74, 0., .20), (2.88, .50, 0., .16), (3.46, .85, 1., .33), (3.60, .85, 1., .33), (3.73, .95, 1., .33), (4.06, .55, 1., .33), (4.38, .50, 1., .33)):
            u = t - a
            if u > 0: r = v * u * (1 + .35 * u); R.append((r, .012 + .10 * r, s * ss(0, .06, u) * np.exp(-r / (.26 if c else .085)), c))
        R = (R + [(0., 1., 0., 0.)] * 8)[:8]
        u = dict(eye=tuple(eye), fwd=tuple(fw), rt=tuple(rt), upv=tuple(up), lens=p["lens"], aspect=asp, pEye=tuple(p["eye"]), pFwd=tuple(p["f"]), pRt=tuple(p["r"]), pUp=tuple(p["u"]), pLens=p["lens"], pAsp=p["asp"],
                 hs=tuple(p["hs"]), drop=.009, onK=lit / 4 * 1.05 + .10 * dot * beat * (1 - warm), sigK=1.0 * sum(arcs) / 3 + .16 * dot * warm * beat, reach=.34, gain=1.9, amb=.58, bar=bars, ring=R, gx=tuple(gx), go=(gx[1] * .016, -gx[0] * .016), glyphA=1.0,
                 dotK=(mixf(.0036, .0062, warm), .0036 * (.8 + .2 * beat), dot * mixf(.55, 1.0, warm) * beat, warm), arcK=(*arcs, 1.0 + .5 * bump(t, 3.73, .04, .22)))
        for i, (k, tx) in enumerate(T.items()): tx.use(i); prog[k] = i
        for k, v in u.items():
            if k in prog: prog[k] = v
        q.render(4, 3)

    def frame(t, sub):
        a = g.frame(draw, t + START[shot], sub, .5); a = bloom(a, .055, knee=.8); h, w = a.shape[:2]
        pk = a.max(-1, keepdims=True); a = np.where(pk > .8, a / pk * (.8 + .2 * (1 - np.exp(-(pk - .8) / .45))) + np.maximum(pk - 1, 0) * .035, a); im = np.clip(a, 0, 1) ** (1 / 2.2)
        f = round((t + START[shot]) * FPS); im += np.random.default_rng(f * 7919 + 5).standard_normal((h, w, 1)).astype(np.float32) * .008 * (1 - .5 * im.mean(-1, keepdims=True))
        return dict(img=(np.clip(im, 0, 1) * 255 + .5).astype(np.uint8))
    return frame
