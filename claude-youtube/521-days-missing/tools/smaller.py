"""smaller.py OUT.mp4 LIMIT_MB [B]: the film a little smaller (the app takes files up to 400 MiB). The largest pieces are encoded once more from the filmed shots, with B times the bits
(same head, so everything still stands behind each other without a new encoding), until the whole stays under LIMIT_MB (millions of bytes)."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parents[1]; os.chdir(R); sys.path.insert(0, str(R / "tools"))
import assemble as A, finish_lut, segments as G
out, limit, b = Path(sys.argv[1]), float(sys.argv[2]) * 1e6, float(sys.argv[3]) if len(sys.argv) > 3 else .8
D = R / "out/film/segs_s"; D.mkdir(exist_ok=True); aud = R / "out/audio/mix_v2.m4a"
shots = json.load(open(G.EDL))["shots"]; size = {s["id"]: G.paths(s)[0].stat().st_size for s in shots}
assert all(G.done(s) for s in shots)
total = sum(size.values()) + aud.stat().st_size; want = total - limit; pick, got = [], 0
for i in sorted(size, key=size.get, reverse=True):
    if got > want: break
    pick.append(i); got += size[i] * (1 - b) * .95
print(f"{total / 1e6:.0f} MB now, {len(pick)} pieces again", flush=True); S = {s["id"]: s for s in shots}
def enc(i):
    f = D / f"{i}.mp4"
    try:
        if f.exists() and A.probe_frames(f) == S[i]["frames"]: return f.stat().st_size      # done before the machine started again
    except Exception: pass
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", A.SHOTS / f"{i}.mp4", "-an", "-vf", finish_lut.FILTER, "-fps_mode", "passthrough", "-frames:v", str(S[i]["frames"]),
                    *map(str, G.ENC), "-x264-params", f"zones=0,100000,b={b}", "-video_track_timescale", "24000", f], check=True)
    assert A.probe_frames(f) == S[i]["frames"], i
    return f.stat().st_size
with ThreadPoolExecutor(3) as p: new = dict(zip(pick, p.map(enc, pick)))
print(f"these pieces: {sum(size[i] for i in pick) / 1e6:.0f} -> {sum(new.values()) / 1e6:.0f} MB", flush=True)
use = {i: D / f"{i}.mp4" if i in new else G.paths(S[i])[0] for i in size}
assert len({G.head(f) for f in use.values()}) == 1, "heads differ"
lst = out.with_suffix(".txt"); lst.write_text("".join(f"file '{use[s['id']]}'\nduration {s['frames'] / A.FPS:.6f}\n" for s in shots))
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", aud, "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", out], check=True); lst.unlink()
pts = sorted(float(x.strip(",")) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.split())
bad = [k for k, (x, y) in enumerate(zip(pts, pts[1:])) if abs(y - x - 1 / A.FPS) > .004]
print(f"wrote {out.name}: {len(pts)} frames, uneven {len(bad)}, {out.stat().st_size / 1e6:.0f} MB = {out.stat().st_size / 2**20:.0f} MiB")
