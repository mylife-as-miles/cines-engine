"""howfar.py: how far a camera move shifts things (pixels of a 1920 frame, first to last frame), for every camera with a depth file"""
import json, sys, numpy as np
sys.path.insert(0, "tools"); import dolly as D
from pathlib import Path
m = json.load(open("design/edit/moves.json")); only = sys.argv[1:]
for k, v in m.items():
    if "/" not in k or (only and k not in only): continue
    st, cam = k.split("/"); d = Path("out/stages") / st
    if not (d / f"{cam}.depth.json").exists() or not (d / f"{cam}.depth.npz").exists(): print(f"{k:32s} no depth yet  {json.dumps(v)}"); continue
    z, meta = D.load(d, cam); s = D.Dolly.__new__(D.Dolly); s.h, s.w = z.shape[0] // 2, z.shape[1] // 2; s.f = meta["lens_mm"] / meta["sensor_mm"] * s.w * 2; s.move = v; W = D.inv(z)
    if v.get("wall"): W = np.maximum(W, np.float32(1 / v["wall"]))
    if v.get("mirror"): W = np.minimum(W, np.float32(1 / v["mirror"]))
    hx, hy = v.get("hold", [.5, .5]); yy, xx = int(np.clip(hy, 0, 1) * (s.h * 2 - 1)), int(np.clip(hx, 0, 1) * (s.w * 2 - 1))
    s.zp = float(v.get("depth") or 1 / np.median(W[max(0, yy - 8):yy + 9, max(0, xx - 8):xx + 9])); s.pivot = np.array([(xx + .5 - s.w) / s.f, (yy + .5 - s.h) / s.f, 1.0]) * s.zp; s.zoom = 1.0
    y, x = np.mgrid[20:s.h * 2:60, 20:s.w * 2:60]; w = W[y, x].ravel(); ok = w > 2e-6; xy = np.stack([x.ravel() / 2, y.ravel() / 2], 1)[ok]; zz = 1 / w[ok]
    a, b = s.points(0., xy, zz), s.points(1., xy, zz); dd = np.linalg.norm(b - a, axis=1) * 1920 / s.w; inside = (np.abs(a - [s.w / 2, s.h / 2]) < [s.w / 2, s.h / 2]).all(1)
    p = np.percentile(dd, [5, 50, 95, 100]); flag = "  <<<<" if p[1] > 160 or p[2] > 330 else ""
    print(f"{k:32s} held at {s.zp:8.2f} m; near {np.percentile(zz,1):6.2f} half {np.percentile(zz,50):7.2f}; moves " + "/".join(f"{q:.0f}" for q in p) + f" px  {json.dumps(v)}{flag}")
