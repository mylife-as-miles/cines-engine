# Top-down look at the invented night country: night_map.py out.png [x0 y0 size]
import sys, time
sys.path.insert(0, "$WORK/night_ws/gfx3")
try: open("/proc/self/autogroup", "w").write("10")
except OSError: pass
import numpy as np, cv2
t0 = time.time(); import shots_night as sn
Ld = sn.land(); print(f"land {time.time()-t0:.1f}s", flush=True); sn._W.clear()
t0 = time.time(); W = sn.world(); print(f"world {time.time()-t0:.1f}s", flush=True)
H = W["land"]["H"]; T = W["land"]["T"].astype(np.float32); Pt, cum = W["Pt"], W["cum"]
print("H range", H.min(), H.max(), "path len", cum[-1], "paper", cum[W["npap"]], "W3", W["W3"], "wn", W["wn"])
print("lights", len(W["lights"][0]), "obj tris", len(W["obj"]) // 3, "mesh verts", len(W["mesh"].verts), "tris", len(W["mesh"].idx) // 3)
G = W["lights"][0]; print("light z range", G[:, 2].min(), G[:, 2].max())
# where her thread crosses the river
q = sn.bil(T[..., 2], Pt[:, 0], Pt[:, 1]); i = np.where(np.abs(q) < 1)[0]; print("over the river at arc", cum[i[0]] if len(i) else None, "to", cum[i[-1]] if len(i) else None)
print("path z above land min", (Pt[W["npap"]+1:, 2] - W["Z"](Pt[W["npap"]+1:, 0], Pt[W["npap"]+1:, 1])).min())
out = sys.argv[1]; x0, y0, sz = (float(v) for v in sys.argv[2:5]) if len(sys.argv) > 4 else (-64000, -64000, 128000)
n = 1024; xs = x0 + (np.arange(n) + .5) / n * sz; X, Y = np.meshgrid(xs, y0 + (np.arange(n)[::-1] + .5) / n * sz)
h = sn.bil(H, X, Y); gx = sn.bil(T[..., 0], X, Y); gy = sn.bil(T[..., 1], X, Y); rq = sn.bil(T[..., 2], X, Y); F = sn.bil(T[..., 3], X, Y)
shade = np.clip(.55 + (-gx * .6 - gy * .3) * 2, 0, 1); base = np.dstack([.25 + .3 * (h > 1500), .45 - .2 * F, .35 + .1 * (h > 3500)]) * shade[..., None]
base[np.abs(rq) < 1] = (1.0, .5, .3)
im = (np.clip(base, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy()
def px(p): return int((p[0] - x0) / sz * n), int((1 - (p[1] - y0) / sz) * n)
for p in G[::3]:
    u, v = px(p)
    if 0 <= u < n and 0 <= v < n: im[v, u] = (120, 230, 255)
for a, b in zip(Pt[:-1:4], Pt[4::4]): cv2.line(im, px(a), px(b), (0, 120, 255), 1)
O = W["obj"][:, :2]; 
for p in O[::30]:
    u, v = px(p)
    if 0 <= u < n and 0 <= v < n: im[v, u] = (255, 255, 255)
cv2.imwrite(out, im); print(out)
