"""path.py: where the phrase "At 9:44 p.m., her mother" stands on screen, frame by frame, for the old dive and the new one (no picture is drawn)"""
import sys, math; sys.path.insert(0, "gfx3")
import numpy as np
import shots_page as sp
from gl import Camera, Track
L = sp.layout(); A = L["cards"]["A"]; size = (L["CW"], A["h"]); FPS = 24; ASP = 16 / 9
class FakeP:
    L = L
    def card(s, cid): c = L["cards"][cid]; return dict(size=(L["CW"], c["h"]), items=c["items"])
    def closeup(s, *a, **k): return None
it = next(i for i in A["items"] if i.get("mark") == "9:44 p.m."); x0, y0, w = it["x"], it["y"], it["w"]
minute, texted, good, end = (sp.word("v2-04-09", "04.05", k) for k in ("minute", "texted", "goodnight", "end")); dur = 106 / 24
def old_view():
    at = Track((0, (450., -430., 0)), (minute, (205., -642., 0)), (good, (x0 + 30, -(y0 - 10), 0)), (dur, (x0 + 29, -(y0 - 10), 0)))
    logd = Track((0, math.log(1450.)), (minute, math.log(330.)), (good, math.log(42.)), (dur, math.log(40.5)))
    fov = Track((0, 30.), (minute, 36.), (good, 58.), (dur, 60.)); head = Track((0, -10.), (minute, 2.), (good, 38.), (dur, 39.)); pitch = Track((0, 62.), (minute, 50.), (good, 34.), (dur, 33.))
    roll = Track((0, -6.), (minute, -2.), (good, 14.), (dur, 15.)); curl = (.02, .015, 0.0, 300.)
    def v(t):
        p = at(t); p[2] = sp.bend((p[0], -p[1]), size, curl); return Camera(p, math.exp(logd(t)), head(t), pitch(t), fov(t), roll(t)), curl
    return v
def new_view():
    f = sp.minute_dive(FakeP(), "v2-04-09", dur); return lambda t: (f.view(t), f.curl(t)), f
def scr(cam, x, y, curl):
    q, w_ = cam.ndc((x, -y, sp.bend((x, y), size, curl)), ASP); return np.array([(q[0] * .5 + .5) * 1920, (.5 - q[1] * .5) * 1080])
def row(v, t):
    cam, curl = v(t); a, b, m, e = (scr(cam, x, 667.7, curl) for x in (52, 336.6, 140, 755)); xh = np.linalg.norm(scr(cam, 140, 667.7, curl) - scr(cam, 140, 667.7 - 13.6, curl)); return a, b, m, e, xh, cam
def inside(p, m=20): return m < p[0] < 1920 - m and m < p[1] < 1080 - m
def storm_view(t):
    """the storm's camera in its page's space"""
    W = STORM(t); cam = W["cam"]; M = W["sheets"][-1]["M"]; R = M[:3, :3]; o = Camera((0, 0, 0), 1, 0, 0, 38); o.lens, o.near, o.far = cam.lens, cam.near, cam.far
    o.eye = R.T @ (cam.eye - M[:3, 3]); o.f, o.r, o.u = R.T @ cam.f, R.T @ cam.r, R.T @ cam.u; k = -o.eye[2] / o.f[2]; o.at = o.eye + o.f * k; o.dist = k; return o, (.03, .035, .4, 420.)
STORM, _ = sp.storm_world(FakeP(), "v2-04-08", 112 / 24)
def table(P, every):
    q = []
    for i, (a, b, m, e, xh, cam) in enumerate(P):
        s = max(np.linalg.norm(b - P[i - 1][1]), np.linalg.norm(a - P[i - 1][0])) if i else 0.; ok = inside(a) and inside(b); all_ = ok and inside(e)
        q.append((ok, xh, s, 0, all_))
        if every(i): print(f"{i:3d} d={cam.dist:6.0f} at=({cam.at[0]:.0f},{-cam.at[1]:.0f}) x-height {xh:5.1f} px  start ({a[0]:.0f},{a[1]:.0f}) mother ends ({b[0]:.0f},{b[1]:.0f}) line ends ({e[0]:.0f},{e[1]:.0f}) moves {s:5.1f} px  {'phrase in' if ok else ''} {'line in' if all_ else ''}")
    return q
if __name__ == "__main__":
    nv, f = new_view(); ov = old_view()
    print("old 04-09"); o = table([row(ov, t / FPS) for t in range(106)], lambda i: i < 30 and i % 4 == 0)
    print("new 04-08, its end"); s_ = table([row(storm_view, t / FPS) for t in range(112)], lambda i: i >= 76 and i % 4 == 3 or i > 107)
    print("new 04-09"); n = table([row(nv, t / FPS) for t in range(106)], lambda i: i < 34 and i % 2 == 0 or i % 16 == 0)
    a, b = row(storm_view, 112 / FPS), row(nv, 0); print("seam: the storm's next frame against the first of the dive:", np.round(a[0] - b[0], 2), np.round(a[1] - b[1], 2), np.round(a[3] - b[3], 2), "lens", a[5].lens, b[5].lens)
    va = row(storm_view, 112 / FPS)[0] - row(storm_view, 111 / FPS)[0]; vb = row(nv, 1 / FPS)[0] - row(nv, 0)[0]; print("motion of the line's start before and after the seam, px a frame:", va.round(2), vb.round(2))
    for name, q in (("old", o), ("new 04-09 alone", n), ("new both", s_ + n)):
        for lim in (16, 20): print(name, f"x-height >= {lim}: phrase in frame {sum(1 for o in q if o[0] and o[1] >= lim)} f, of these moving < 40 px a frame {sum(1 for o in q if o[0] and o[1] >= lim and o[2] < 40)} f, whole line {sum(1 for o in q if o[4] and o[1] >= lim)} f")
