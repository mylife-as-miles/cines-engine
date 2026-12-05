"""Take 7's free fix (the author's CapCut take "Don't.", 2 December 2026): one picture fix; the sound is kept as it is.

1. The head of cut 8 (frames 535-538, 22.29-22.46 s): the model opens the cut on four frames of another layout (Stan
   smaller and further left, calm, looking down, the mug shelf behind him), then jumps at frame 539 to the cut's own
   close layout (the fridge and the mountain picture at the left, the noticeboard at the right), where Stan's startled
   reaction plays. The four frames are a flash of a different shot, a sixth of a second long: they read as a jump, not
   as a take. They are replaced by the cut's first drawing in its own layout (frame 539: Stan glancing down at his
   empty fingers, mouth barely open), so the cut opens on its own layout at its own cut point (22.29 s) and plays on from 539 as
   the model drew it. The gasp in the sound (22.40-22.55 s) still lands on the reaction (frames 539-541); the line
   "I wasn't going to-" (from about 23.1 s) is untouched.

Not fixed here (reported in prompts/K07_dont.md): Stan's dark pointed nails in cuts 7 and 8 (a redraw), the brass peg
that stays on the base while the lifted angel carries a peg of its own (cuts 7 and 9).

Usage: fix_k07.py IN.mp4 OUT.mp4 [--pix-fmt yuv444p] [--check DIR]
"""
import subprocess
import sys

import cv2
import numpy as np

SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]

FLASH = (535, 539)   # frames replaced, end exclusive
FIRST = 539          # the cut's first drawing in its own layout


def main():
    inp, outp = sys.argv[1], sys.argv[2]
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    h, w = frames[0].shape[:2]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", pix, "-c:a", "copy", outp],
                           stdin=subprocess.PIPE)
    for i, f in enumerate(frames):
        g = frames[FIRST] if FLASH[0] <= i < FLASH[1] else f
        if check and i in (534, 535, 537, 539, 541):
            cv2.imwrite(f"{check}/fix_{i}.jpg", np.hstack([f, g]))
        enc.stdin.write(g.tobytes())
    enc.stdin.close()
    enc.wait()
    print("fixed", len(frames), "frames;", FLASH[1] - FLASH[0], "replaced by frame", FIRST)


if __name__ == "__main__":
    main()
