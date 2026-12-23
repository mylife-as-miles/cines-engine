"""segments.py: the finished film, shot by shot, so that one changed shot does not mean encoding all of them again.

Every shot in out/film/shots is encoded once with the finishing curve and the film's final settings into out/film/segs. The film is
then those pieces put behind each other without encoding them again, with the finished mix. All cuts in the film are straight, so
every shot may begin with its own key picture.

    python tools/segments.py fill [--jobs 2]      encodes what is new or changed, says what is not filmed yet
    python tools/segments.py join OUT.mp4 --audio out/audio/mix_v2.m4a [--from T0 --to T1]
"""
import argparse
import fcntl
import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assemble as A          # noqa: E402
import finish_lut             # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SEGS = ROOT / "out/film/segs"
EDL = ROOT / "design/edit/EDL_v2.json"
# the same for every piece: only pieces with the same head can stand behind each other without a new encoding
ENC = ["-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1", "-preset", "veryfast", "-crf", "17", "-maxrate", "16M", "-bufsize", "32M", "-aq-mode", "3",
       "-g", "48", "-keyint_min", "1", "-flags", "+cgop", "-pix_fmt", "yuv420p", "-threads", "2", *A.TAGS]


def stamp(shot):
    f = A.SHOTS / f"{shot['id']}.mp4"
    st = f.stat()
    h = hashlib.sha1(f"{st.st_mtime_ns} {st.st_size} {shot['frames']} {' '.join(map(str, ENC))} {finish_lut.FILTER}".encode())
    h.update((ROOT / finish_lut.CUBE).read_bytes())
    return h.hexdigest()


def paths(shot):
    return SEGS / f"{shot['id']}.mp4", SEGS / f".{shot['id']}.stamp"


def done(shot):
    f, s = paths(shot)
    return f.exists() and s.exists() and A.is_current(shot) and s.read_text() == stamp(shot)


def encode(shot):
    f, s = paths(shot)
    mark, tmp = stamp(shot), f.with_suffix(".tmp.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", A.SHOTS / f"{shot['id']}.mp4", "-an", "-vf", finish_lut.FILTER, "-fps_mode", "passthrough",
                    "-frames:v", str(shot["frames"]), *map(str, ENC), "-video_track_timescale", "24000", tmp], check=True, cwd=ROOT)
    n = A.probe_frames(tmp)
    if n != shot["frames"]:
        print(f"{shot['id']}: {n} frames, the edit list has {shot['frames']}")
        tmp.unlink()
        return False
    s.unlink(missing_ok=True)
    tmp.rename(f)
    s.write_text(mark)
    return True


def fill(ids=None, jobs=1):
    SEGS.mkdir(parents=True, exist_ok=True)
    lock = open(SEGS / ".lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX)
    shots = [s for s in json.load(open(EDL))["shots"] if not ids or s["id"] in ids]
    missing = [s["id"] for s in shots if not A.is_current(s)]
    todo = [s for s in shots if s["id"] not in missing and not done(s)]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        good = list(pool.map(encode, todo))
    missing += [s["id"] for s, ok in zip(todo, good) if not ok]
    print(f"{sum(good)} new pieces; not ready: {' '.join(missing) or 'none'}", flush=True)
    return missing


def head(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_streams", "-show_data", "-show_entries", "stream=extradata", "-of", "csv=p=0", f], capture_output=True, text=True)
    return hashlib.sha1(r.stdout.encode()).hexdigest()


def join(out, audio, t0=None, t1=None):
    edl = json.load(open(EDL))
    part = [s for s in edl["shots"] if (t0 is None or s["start"] >= t0 - .02) and (t1 is None or s["start"] < t1 - .02)]
    miss = [s["id"] for s in part if not done(s)]
    if miss:
        raise SystemExit(f"not ready: {' '.join(miss)}")
    heads = {head(paths(s)[0]) for s in part}
    if len(heads) != 1:
        raise SystemExit("the pieces do not have the same head; delete out/film/segs and fill again")
    n, a0 = sum(s["frames"] for s in part), part[0]["start_frame"] / A.FPS
    T = n / A.FPS
    out = Path(out)
    lst = out.with_suffix(".txt")
    lst.write_text("".join(f"file '{paths(s)[0]}'\nduration {s['frames'] / A.FPS:.6f}\n" for s in part))
    tmp = out.with_suffix(".tmp.mp4")
    whole = len(part) == len(edl["shots"])
    if whole:
        aud = ["-i", audio, "-map", "0:v", "-map", "1:a", "-c:a", "copy"]
    else:
        end = part[-1]["id"] == edl["shots"][-1]["id"]
        aud = ["-ss", f"{a0:.6f}", "-t", f"{T:.6f}", "-i", audio, "-map", "0:v", "-map", "1:a", "-af",
               "aresample=48000,asetpts=PTS-STARTPTS" + ("" if end else f",afade=t=out:st={T - .6:.3f}:d=0.6"), "-c:a", "aac", "-b:a", "256k"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, *aud, "-c:v", "copy", "-movflags", "+faststart", tmp], check=True)
    pts = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time", "-of", "csv=p=0", tmp], capture_output=True, text=True).stdout.split()
    pts = sorted(float(x.strip(",")) for x in pts)
    bad = [k for k, (a, b) in enumerate(zip(pts, pts[1:])) if abs(b - a - 1 / A.FPS) > .004]
    if len(pts) != n or bad:
        raise SystemExit(f"{len(pts)} pictures, {n} wanted; uneven at {bad[:8]}")
    lst.unlink()
    os.replace(tmp, out)
    print(f"wrote {out}: {len(part)} shots, {n} frames, {T:.2f} s, {out.stat().st_size / 1e6:.0f} MB")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("what", choices=["fill", "join"])
    p.add_argument("args", nargs="*")
    p.add_argument("--audio", default="out/audio/mix_v2.m4a")
    p.add_argument("--from", dest="t0", type=float)
    p.add_argument("--to", dest="t1", type=float)
    p.add_argument("--jobs", type=int, default=1)
    a = p.parse_args()
    os.chdir(ROOT)
    if a.what == "fill":
        fill(a.args, a.jobs)
    else:
        join(a.args[0], a.audio, a.t0, a.t1)
