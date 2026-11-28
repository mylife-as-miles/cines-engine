"""A 24 fps preview MP4 from a sparse render (every Nth frame), each rendered frame held until the next one, graded
with the film's grade A and converted to BT.709 exactly as scenes/anim_tests/encode.py does; plus graded start,
middle and end stills (JPEG) beside it.

    python3 scenes/anim_beats/preview_encode.py --frames out/anim_beats/preview_frames/B7 --out out/anim_beats/preview_B7.mp4 \
            --first 1 --last 128 [--stills 1,64,128]

Only ffmpeg and the repository's scenes/shoot.py (for GRADE) are needed.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "anim_tests"))
import encode as E  # noqa: E402  (scenes/anim_tests/encode.py: TO_YUV, TAGS, grade_filter_yuv, grade_from_shoot)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--first", type=int, required=True)
    ap.add_argument("--last", type=int, required=True)
    ap.add_argument("--stills", default=None, help="frame numbers for graded stills (default first, middle, last rendered)")
    ap.add_argument("--crf", type=int, default=18)
    a = ap.parse_args()
    grade = E.grade_from_shoot(os.path.join(os.path.dirname(HERE), "shoot.py")).replace("allf=u", "allf=t+u")
    have = sorted(int(f[:4]) for f in os.listdir(a.frames) if f.endswith(".png") and not f.startswith("."))
    have = [f for f in have if a.first <= f <= a.last]
    if not have:
        sys.exit("PREVIEW error: no frames")
    tmp = tempfile.mkdtemp()
    k = 0
    for i in range(a.first, a.last + 1):
        src = max([f for f in have if f <= i] or [have[0]])          # hold the last rendered frame
        os.symlink(os.path.abspath(os.path.join(a.frames, f"{src:04d}.png")), os.path.join(tmp, f"{k:05d}.png"))
        k += 1
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", os.path.join(tmp, "%05d.png"),
           "-vf", E.grade_filter_yuv(grade), "-c:v", "libx264", "-preset", "medium", "-crf", str(a.crf),
           "-pix_fmt", "yuv420p", *E.TAGS, "-color_range", "tv", "-movflags", "+faststart", a.out]
    try:
        subprocess.run(cmd, check=True)
    finally:
        shutil.rmtree(tmp)
    stills = [int(v) for v in a.stills.split(",")] if a.stills else [have[0], have[len(have) // 2], have[-1]]
    base = os.path.splitext(a.out)[0]
    for f in stills:
        src = max([g for g in have if g <= f] or [have[0]])
        still_grade = grade.replace("allf=t+u", "allf=u")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(a.frames, f"{src:04d}.png"),
                        "-vf", still_grade, "-q:v", "2", f"{base}_f{src:04d}.jpg"], check=True)
    print(f"PREVIEW {a.out}: frames {a.first}-{a.last} at 24 fps from {len(have)} rendered ({have[0]}..{have[-1]}), "
          f"grade A, BT.709; stills {[f'{base}_f{max([g for g in have if g <= f] or [have[0]]):04d}.jpg' for f in stills]}")


if __name__ == "__main__":
    main()
