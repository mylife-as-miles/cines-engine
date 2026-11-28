"""Free local previews of a camera-move shot: every n-th frame rendered small, graded with grade A and encoded at
24 fps holding each frame n times, plus graded start / middle / end stills and the speed the film measures.

    python3 scenes/anim_moves/preview.py stills <frames dir> <out dir>              graded JPGs of every frame
    python3 scenes/anim_moves/preview.py video <frames dir> <out.mp4> [--step 3] [--first 1 --last N]
                                                   [--cut0 11 --cut1 N-10] [--measure]

The grade is scenes/shoot.py GRADE with its grain made temporal and the BT.709 conversion where ffmpeg's own (BT.601)
one would sit, exactly as scenes/anim_tests/encode.py grades the GPU frames. --measure runs the film's motion
measurement (scratchpad analysis/shot_motion.py) on the body of the shot (handles cut off) and prints %/s.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "anim_tests"))
import encode as E  # noqa: E402

SHOOT = os.path.join(HERE, "..", "shoot.py")
SCRATCH = "/tmp/claude-0/-home-user-cines-engine/73593c7c-6dfc-5879-82bf-97979958b8ab/scratchpad"
MOTION = (os.path.join(SCRATCH, "gfxenv", "bin", "python"), os.path.join(SCRATCH, "analysis", "shot_motion.py"))


def grade():
    return E.grade_from_shoot(SHOOT)


def frames_in(d):
    return sorted((int(f[:-4][-4:]), os.path.join(d, f)) for f in os.listdir(d)
                  if f.endswith(".png") and not f.startswith("."))


def stills(d, out):
    os.makedirs(out, exist_ok=True)
    g = grade().replace("allf=u", "allf=t+u")
    for n, p in frames_in(d):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", g, "-q:v", "3",
                        os.path.join(out, f"{n:04d}.jpg")], check=True)
    print(f"PREVIEW stills -> {out}")


def video(d, out, step, first=None, last=None, cut=None, measure=False):
    fr = frames_in(d)
    if first is not None:
        fr = [x for x in fr if x[0] >= first]
    if last is not None:
        fr = [x for x in fr if x[0] <= last]
    tmp = tempfile.mkdtemp()
    for i, (_, p) in enumerate(fr):
        os.symlink(os.path.abspath(p), os.path.join(tmp, f"{i:05d}.png"))
    vf = "fps=24," + E.grade_filter_yuv(grade().replace("allf=u", "allf=t+u"))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", f"{24 / step:g}", "-i",
                    os.path.join(tmp, "%05d.png"), "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-pix_fmt", "yuv420p", *E.TAGS, "-color_range", "tv", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp)
    f0 = fr[0][0]
    print(f"PREVIEW {out}: {len(fr)} rendered frames ({fr[0][0]}-{fr[-1][0]}, every {step}) held {step}x at 24 fps")
    if measure and cut:
        c0, c1 = cut
        t0, t1 = (c0 - f0) / 24.0, (c1 + 1 - f0) / 24.0
        cuts = os.path.splitext(out)[0] + ".cuts.txt"
        with open(cuts, "w") as f:
            f.write(f"{t0:.4f}\n{t1:.4f}\n")
        res = os.path.splitext(out)[0] + ".motion.json"
        subprocess.run([*MOTION, out, cuts, res], check=True, capture_output=True)
        m = json.load(open(res))["shots"][1]
        pct = m["cam_px_per_quarter_s"] / 320 * 100 * 4 if m["cam_px_per_quarter_s"] is not None else None
        m["pct_per_s"] = round(pct, 2) if pct is not None else None
        json.dump(m, open(res, "w"), indent=1)
        print(f"MEASURE {os.path.basename(out)} body {t0:.2f}-{t1:.2f} s: {m['pct_per_s']} %/s of frame width "
              f"(cam {m['cam_px_per_quarter_s']} px per 0.25 s at 320; local p90 {m['local_p90']}, luma {m['luma']})")
        return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("stills", "video"))
    ap.add_argument("frames")
    ap.add_argument("out")
    ap.add_argument("--step", type=int, default=3)
    ap.add_argument("--first", type=int)
    ap.add_argument("--last", type=int)
    ap.add_argument("--cut0", type=int)
    ap.add_argument("--cut1", type=int)
    ap.add_argument("--measure", action="store_true")
    a = ap.parse_args()
    if a.mode == "stills":
        stills(a.frames, a.out)
    else:
        cut = (a.cut0, a.cut1) if a.cut0 and a.cut1 else None
        video(a.frames, a.out, a.step, a.first, a.last, cut, a.measure)


if __name__ == "__main__":
    main()
