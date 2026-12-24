# Every frame of the night shots where the night grade is on, at 480x270: the graded stats (luma mean, p90, p99) over a grid of
# exposures and two curve strengths, with the shot's own shoulder, for build_ae3.py. The finish's per-pixel steps as in
# night_measure2.py (grain left out); checked against the real finish on the first frame of each shot.
#   night_measure3.py OUT.json SHOT:f0:f1 ...      (resumes: frames already in OUT are skipped)
import json, sys, time
from pathlib import Path
WS = Path("$WORK/night_ws"); sys.path.insert(0, str(WS / "gfx3"))
try: open("/proc/self/autogroup", "w").write("10")
except OSError: pass
import numpy as np

EG = np.array([.62, .76, .88, 1.0, 1.15, 1.35, 1.65]); CAS = (1.6, 2.4); GW, GH = 480, 270
LUM, Y = np.array([.2126, .7152, .0722], np.float32), np.array([.299, .587, .114], np.float32)
yy, xx = np.mgrid[0:GH, 0:GW].astype(np.float32); D = ((xx / GW - .5) ** 2 * 1.1 + (yy / GH - .5) ** 2) * 2


def shoulder_f(x, s, k=.70, c=.80):
    h = (1 - k) * c; y = np.where(x > k, k + h * (1 - np.exp(-(x - k) / h)), x); return x + s * (y - x)


def pix(a, vig, w, ca, sh, p_=.25):
    L = a @ LUM + 1e-6; T = L * (1 + L / 9.0) / (1 + L * .82); r = a * (T / L)[..., None]
    pk = r.max(-1, keepdims=True); r = np.where(pk > 1, 1 - (1 - np.minimum(r / pk, 1)) * np.exp(-(pk - 1) * .55), r)
    r = np.clip(r, 0, 1) ** (1 / 2.2); x = r * r * (3 - 2 * r); r = r + .22 * (x - r)
    l = r @ Y; r += (l[..., None] - .5) * np.array([.022, .0, -.026], np.float32)
    r = np.clip(r * (1 - vig * D ** 1.2)[..., None], 0, 1)
    if w > 0: r = np.clip(r + ca * w * (r - p_) * r * (1 - r) ** 2, 0, 1)
    if sh > 0: r = shoulder_f(r, sh)
    L = (r @ Y) * 255; return [round(float(L.mean()), 2), round(float(np.percentile(L, 90)), 2), round(float(np.percentile(L, 99)), 2)]


if __name__ == "__main__":
    from gl import FPS, GL, bloom, finish
    import shots_night
    shots_night.MEASURE = True
    E = {s["id"]: s for s in json.loads((WS / "design/edit/EDL_v2.json").read_text())["shots"]}
    g = GL(GW, GH); out = json.loads(Path(sys.argv[1]).read_text()) if Path(sys.argv[1]).exists() else {}
    for job in sys.argv[2:]:
        shot, f0, f1 = job.split(":"); f0, f1 = int(f0), int(f1); T0 = time.time()
        f = shots_night.make(shot, g, E[shot]["frames"] / FPS); rows = {q["fr"]: q for q in out.get(shot, [])}; first = True
        print(f"{shot} ready {time.time() - T0:.0f}s", flush=True)
        for fr in range(f0, f1 + 1):
            if fr in rows: continue
            T1 = time.time(); r = f(fr / FPS, 1); w = float(r["w"]); sh = float(r.get("sh", 0.0)); T2 = time.time()
            if w <= 0: rows[fr] = dict(t=round(fr / FPS, 4), fr=fr, w=0.0)
            else:
                fin = r["finish"]; A = bloom(np.maximum(r["hdr"], 0) * fin.get("exposure", 1.0), fin.get("glow", .10))
                S = [[pix(A * e ** w, fin.get("vig", .20), w, ca, sh) for e in EG] for ca in CAS]; chk = ""
                if first:
                    x = finish(r["hdr"], fr, **fin).astype(np.float32) / 255; x = np.clip(x + CAS[0] * w * (x - .25) * x * (1 - x) ** 2, 0, 1)
                    L = (shoulder_f(x, sh) @ Y) * 255; chk = f"   real finish at 1: {L.mean():5.1f} {np.percentile(L, 90):5.1f} {np.percentile(L, 99):5.1f}"; first = False
                rows[fr] = dict(t=round(fr / FPS, 4), fr=fr, w=round(w, 4), sh=round(sh, 4), S=S)
                print(f"{shot} {fr:3d} {fr / FPS:5.2f} w {w:.2f}  at 1: {S[0][3][0]:5.1f} {S[0][3][1]:5.1f} {S[0][3][2]:5.1f}   "
                      f"render {T2 - T1:.0f}s stats {time.time() - T2:.0f}s{chk}", flush=True)
            out[shot] = [rows[k] for k in sorted(rows)]; Path(sys.argv[1]).write_text(json.dumps(out))
    print("measured", flush=True)
