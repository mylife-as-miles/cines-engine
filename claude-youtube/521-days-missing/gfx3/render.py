"""Render the 3D graphics shots.

    <gfx python> gfx3/render.py v2-03-03 --still 0.5,2.0,4.0 --size 960x540        # stills for checking
    <gfx python> gfx3/render.py v2-03-03 [--size 1920x1080 --sub 6]                 # out/gfx3/v2-03-03.mp4, the cut's exact length

A whole shot is rendered in pieces of 12 frames, kept in out/gfx3/.parts. If the job is stopped, run the same command again: it goes on after
the last whole piece. Pieces are thrown away as soon as the shot's own code or shaders have changed.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv2
from gl import FPS, GL, finish

ROOT = Path(__file__).resolve().parent.parent
MODULES = {"v2-01-01": "shots_map", "v2-03-03": "shots_map", "v2-03-04": "shots_map", "v2-06-11": "shots_map", "v2-03-06": "shots_water"}
MODULES.update({k: "shots_lines" for k in ("v2-05-05", "v2-05-08", "v2-05-13", "v2-07-02", "v2-07-11")})
MODULES.update({k: "shots_year" for k in ("v2-04-01", "v2-04-03", "v2-04-04", "v2-08-05")})
MODULES.update({k: "shots_phone" for k in ("v2-05-03", "v2-05-04")})
MODULES.update({k: "shots_page" for k in ("v2-04-08", "v2-04-09", "v2-06-05", "v2-06-06", "v2-09-01", "v2-09-02", "v2-09-03", "v2-09-04", "v2-09-05")})
MODULES.update({k: "shots_windows" for k in ("v2-04-03b", "v2-09-02")})      # the hillside of lit windows (after shots_page: it took v2-09-02 over)
MODULES["v2-08-01"] = "shots_passed"                       # the message crosses the dark country to Oregon
MODULES["v2-06-01p"] = "shots_monitor"                     # the picture on the monitor in v2-06-01, as long as that shot


def signature(shot):
    """The code and shaders a shot is made of, as a short hash."""
    d = Path(__file__).resolve().parent; text = "".join((d / f).read_text() for f in ("gl.py", f"{MODULES[shot]}.py")); use = {d / "gl.py", d / f"{MODULES[shot]}.py"}
    for p in sorted([*d.glob("*.py"), *d.glob("*.js"), *d.glob("shaders/*.glsl")]):
        if p.stem != "render" and p.stem in text: use.add(p)
    return hashlib.md5(b"".join(p.read_bytes() for p in sorted(use))).hexdigest()[:10]


def encode(dst, frames, w, h):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                           "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(dst)], stdin=subprocess.PIPE)
    for im in frames: ff.stdin.write(im.tobytes())
    ff.stdin.close()
    if ff.wait(): sys.exit(f"ffmpeg failed on {dst}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("shot"); ap.add_argument("--still"); ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--sub", type=int, default=6); ap.add_argument("--from", dest="a", type=int, default=0); ap.add_argument("--to", dest="b", type=int)
    ap.add_argument("--out"); a = ap.parse_args(); w, h = map(int, a.size.split("x"))
    try: open("/proc/self/autogroup", "w").write(os.environ.get("GFX_AG") or ("0" if MODULES[a.shot] in ("shots_page", "shots_night") else "3"))     # the rooms render first (where the kernel groups jobs by session, `nice` alone
    except OSError: pass                                                                              # does nothing between them); the page shots have the longest line, so they come next
    e = {s["id"]: s for s in json.loads((ROOT / "design/edit/EDL_v2.json").read_text())["shots"]}[a.shot.rstrip("p")]; n = e["frames"]
    t0 = time.time(); g = GL(w, h); shot = __import__(MODULES[a.shot]).make(a.shot, g, n / FPS); sig = signature(a.shot); print(f"ready {time.time() - t0:.1f}s", flush=True)
    def one(f):
        r = shot(f / FPS, a.sub)
        im = r["img"] if "img" in r else finish(r["hdr"], f, **r.get("finish", {}))       # "img": made from graded pictures, already finished
        return r["over"](im) if r.get("over") else im
    o = ROOT / "out/gfx3"; o.mkdir(parents=True, exist_ok=True)
    if a.still:
        for s in a.still.split(","):
            t1 = time.time(); im = one(round(float(s) * FPS)); p = o / f"still_{a.shot}_{s}.png"; cv2.imwrite(str(p), im[..., ::-1]); print(p, f"{time.time() - t1:.1f}s", flush=True)
        sys.exit()
    dst = Path(a.out) if a.out else o / f"{a.shot}.mp4"
    if a.a or a.b:
        b = a.b or n; encode(dst, (one(f) for f in range(a.a, b)), w, h); print(dst, b - a.a, f"{time.time() - t0:.0f}s"); sys.exit()
    parts = o / ".parts" / a.shot / f"{w}x{h}_{a.sub}_{n}_{sig}"; made = 0
    for old in (o / ".parts" / a.shot).glob(f"{w}x{h}_*"):
        if old != parts: shutil.rmtree(old)
    parts.mkdir(parents=True, exist_ok=True); names = [parts / f"{f:04d}.mp4" for f in range(0, n, 12)]
    for f, p in zip(range(0, n, 12), names):
        if p.exists(): continue
        t1 = time.time(); k = min(f + 12, n); tmp = p.with_suffix(".tmp.mp4"); encode(tmp, (one(x) for x in range(f, k)), w, h); tmp.rename(p); made += k - f
        print(f"{a.shot} {k}/{n} {(time.time() - t1) / (k - f):.1f}s a frame", flush=True)
    lst = parts / "list.txt"; lst.write_text("".join(f"file '{p}'\n" for p in names)); tmp = dst.with_name(f".join_{a.shot}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(tmp)], check=True)
    v = cv2.VideoCapture(str(tmp)); got = 0
    while v.grab(): got += 1
    if got != n: sys.exit(f"{a.shot}: {got} frames after joining, not {n}")
    tmp.rename(dst); shutil.rmtree(parts); print(dst, n, f"{time.time() - t0:.0f}s, {made} new frames")
