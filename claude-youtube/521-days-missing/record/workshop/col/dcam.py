"""One finished picture through the camera: python dcam.py STAGE CAM 'JSON move' u,u,... -> scratch col/cam_<cam>_<u>.png"""
import sys, json, time, numpy as np, cv2
try: open("/proc/self/autogroup", "w").write("-3")
except OSError: pass
R = "/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path.insert(0, R + "tools"); import dolly; from match_back import match
st, cam, mv, us = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]), [float(x) for x in sys.argv[4].split(",")]
t = time.time(); z, meta = dolly.load(R + f"out/stages/{st}", cam); print("load", round(time.time() - t, 1), {k: v for k, v in meta.items() if k not in ("matrix_world", "names", "objects")})
fin = z[np.isfinite(z) & (z < 1e6)]; print("depth", z.shape, [round(float(np.percentile(fin, p)), 2) for p in (0.1, 5, 50, 95, 99.9)])
import glob, os
pics = [p for p in [R + f"out/stages/{st}/color_{cam}.png"] + sorted(glob.glob(R + f"out/stages/{st}/c[0-9]_{cam}.png"), reverse=True) + sorted(glob.glob(R + f"out/stages/{st}/c[0-9]_{cam.replace('_night', '').replace('_dawn', '')}.png"), reverse=True) if os.path.exists(p)]; print("picture", os.path.basename(pics[0]))
rgb = cv2.imread(pics[0]); rgb = (rgb if rgb.shape[1] == 1920 else cv2.resize(rgb, (1920, 1080), interpolation=cv2.INTER_CUBIC))[:, :, ::-1].copy(); t = time.time(); D = dolly.Dolly(rgb, z, meta, mv, back=match(rgb, z, dolly.back(R + f"out/stages/{st}", cam, z, mv))); print("ready", round(time.time() - t, 1), D.info, "zoom", round(D.zoom, 3))
O = "$WORK/col/"
for u in us:
    t = time.time(); a = D.frame(u); print("frame", u, round(time.time() - t, 2)); cv2.imwrite(O + f"cam_{cam}_{u:g}.png", a[:, :, ::-1])
