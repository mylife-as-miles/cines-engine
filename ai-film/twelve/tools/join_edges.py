"""Measure a dark wipe (a coat, a trunk, a wall crossing the lens) at a take's end or start.

    python3 tools/join_edges.py out/takes/drafts/TAKE3_draft1_norope.mp4 690 721

For each frame: mean luma (full range, 0-255), the share of columns that are dark
(column mean over rows 10%-90% below 24) and the x-range of what is still lit, as a
share of the width. Read the lit range frame to frame to see which way the dark edge
travels and how fast; `edit/JOINS.md` says how the cuts are chosen from it.
"""
import subprocess
import sys

import numpy as np


def frames(path, start, end):
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height", "-of", "csv=p=0", path],
                           capture_output=True, text=True, check=True).stdout.strip()
    w, h = (int(v) for v in probe.split(",")[:2])
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf",
           f"trim=start_frame={start}:end_frame={end},setpts=PTS-STARTPTS,format=gray",
           "-fps_mode", "passthrough", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32), w, h


def main():
    path, start, end = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    thr = float(sys.argv[4]) if len(sys.argv) > 4 else 24.0
    f, w, h = frames(path, start, end)
    for i, fr in enumerate(f):
        col = fr[int(.1 * h):int(.9 * h)].mean(0)
        dark = col < thr
        lit = np.where(~dark)[0]
        rng = f"lit x {lit.min() / w:.2f}-{lit.max() / w:.2f}" if len(lit) else "all dark"
        print(f"f{start + i:4d}  mean {fr.mean():6.1f}  dark {dark.mean():.2f}  {rng}")


if __name__ == "__main__":
    main()
