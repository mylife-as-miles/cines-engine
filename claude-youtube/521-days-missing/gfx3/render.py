"""Render the 3D graphics shots.

    <gfx python> gfx3/render.py v2-03-03 --still 0.5,2.0,4.0 --size 960x540        # stills for checking
    <gfx python> gfx3/render.py v2-03-03 [--size 1920x1080 --sub 6]                 # out/gfx3/v2-03-03.mp4, the cut's exact length
"""
import argparse, json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv2
from gl import FPS, GL, finish

ROOT = Path(__file__).resolve().parent.parent
MODULES = {"v2-01-01": "shots_map", "v2-03-03": "shots_map", "v2-03-04": "shots_map", "v2-06-11": "shots_map", "v2-03-06": "shots_water"}
MODULES.update({k: "shots_lines" for k in ("v2-05-05", "v2-05-08", "v2-05-13", "v2-07-02", "v2-07-11")})
MODULES.update({k: "shots_year" for k in ("v2-04-01", "v2-04-03", "v2-04-04", "v2-08-05")})
MODULES.update({k: "shots_page" for k in ("v2-04-08", "v2-04-09", "v2-06-05", "v2-06-06", "v2-09-01", "v2-09-02", "v2-09-03", "v2-09-04", "v2-09-05")})

if __name__ == "__main__":
    try: open("/proc/self/autogroup", "w").write("10")       # the rooms render first: where the kernel groups jobs by session, `nice` alone does nothing between them
    except OSError: pass
    ap = argparse.ArgumentParser(); ap.add_argument("shot"); ap.add_argument("--still"); ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--sub", type=int, default=6); ap.add_argument("--from", dest="a", type=int, default=0); ap.add_argument("--to", dest="b", type=int)
    ap.add_argument("--out"); a = ap.parse_args(); w, h = map(int, a.size.split("x"))
    e = {s["id"]: s for s in json.loads((ROOT / "design/edit/EDL_v2.json").read_text())["shots"]}[a.shot]; n = e["frames"]
    t0 = time.time(); g = GL(w, h); shot = __import__(MODULES[a.shot]).make(a.shot, g, n / FPS); print(f"ready {time.time() - t0:.1f}s", flush=True)
    def one(f):
        r = shot(f / FPS, a.sub)
        im = finish(r["hdr"], f, **r.get("finish", {}))
        return r["over"](im) if r.get("over") else im
    o = ROOT / "out/gfx3"; o.mkdir(parents=True, exist_ok=True)
    if a.still:
        for s in a.still.split(","):
            t1 = time.time(); im = one(round(float(s) * FPS)); p = o / f"still_{a.shot}_{s}.png"; cv2.imwrite(str(p), im[..., ::-1]); print(p, f"{time.time() - t1:.1f}s", flush=True)
        sys.exit()
    b = a.b or n; dst = Path(a.out) if a.out else o / f"{a.shot}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                           "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(dst)], stdin=subprocess.PIPE)
    for f in range(a.a, b): ff.stdin.write(one(f).tobytes())
    ff.stdin.close(); ff.wait(); print(dst, b - a.a, f"{time.time() - t0:.0f}s")
