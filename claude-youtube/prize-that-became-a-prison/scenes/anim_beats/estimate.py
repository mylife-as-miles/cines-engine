"""The GPU estimate for the animated key beats, from this machine's CPU measurements (scenes/anim_tests/measure_cpu.py
logs) scaled by the calibration run on one RTX PRO 6000 (28 Nov, Cycles, two Blender processes per GPU).

    python3 scenes/anim_beats/estimate.py

Calibration (out/anim_tests/logs/measure_*.log against out/anim_tests/gpu_lean/out/logs/*cycles*):
  shot  CPU sampling at 1920x1080, 128 spp   box steady s/frame (per-process median / 2)   ratio box s per 1000 cpu-s
  A     2794 cpu-s                           5.08 / 2 = 2.54                              0.91
  B     2193 cpu-s                           5.62 / 2 = 2.81                              1.28
  C     5893 cpu-s                           15.5 / 2 = 7.76                              1.32
The first frame of each process took 107-118 s while OptiX compiled its kernels (A, C) and 14 s once they were cached
(B). A beat is charged STARTUP s of box time on top of its frames. Each beat is priced with the ratio of the
calibration shot it most resembles, and again at the highest ratio (1.32) as the upper bound.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.dirname(os.path.dirname(HERE))
CREDITS_PER_HOUR = 98.0
STARTUP = 120.0
RATIO = {"A": 0.909, "B": 1.281, "C": 1.317}
CAL = {"A": 2.54, "B": 2.81, "C": 7.76}       # measured box steady s/frame of the calibration shots themselves
# beat id: (measure log, frames, analog calibration shot, label)
BEATS = [
    ("B1", None, 116, "A", "typing close-up (calibration shot A itself)"),
    ("B2", None, 116, "B", "walk to the scale (calibration shot B itself)"),
    ("B3", None, 96, "C", "corridor dust (calibration shot C itself)"),
    ("B4", "out/anim_beats/logs/measure_AB_HK.log", 96, "C", "Hong Kong rain walk"),
    ("B5a", "out/anim_beats/logs/measure_B5_overhead.log", 140, "B", "belt overhead"),
    ("B5b", "out/anim_beats/logs/measure_B5_curtain.log", 128, "B", "belt curtain"),
    ("B5c", "out/anim_beats/logs/measure_B5_belt.log", 128, "B", "belt tunnel (not listed)"),
    ("B6", "out/anim_beats/logs/measure_B6_tote.log", 128, "A", "tote lift close-up"),
    ("B7", "out/anim_beats/logs/measure_B7_door.log", 128, "C", "cell door"),
]


def sampling_1080(path):
    txt = open(os.path.join(PROD, path)).read()
    m = re.search(r"sampling (\d+) cpu-s at \S+ -> (\d+) cpu-s at 1920x1080", txt)
    o = re.search(r"per-frame overhead (\d+) cpu-s", txt)
    return (int(m.group(2)), int(o.group(1))) if m else (None, None)


def main():
    rows, tot, tot_hi = [], 0.0, 0.0
    for bid, log, frames, analog, label in BEATS:
        if log is None:
            s, over = None, None
            steady = steady_hi = CAL[analog]
        else:
            if not os.path.exists(os.path.join(PROD, log)):
                rows.append(f"{bid:4s} {label:34s} (not measured: {log} missing)")
                continue
            s, over = sampling_1080(log)
            if s is None:
                rows.append(f"{bid:4s} {label:34s} (measure log incomplete)")
                continue
            steady, steady_hi = s * RATIO[analog] / 1000.0, s * max(RATIO.values()) / 1000.0
        box = STARTUP + frames * steady
        box_hi = STARTUP + frames * steady_hi
        cr, cr_hi = box / 3600 * CREDITS_PER_HOUR, box_hi / 3600 * CREDITS_PER_HOUR
        if "not listed" not in label:
            tot += cr
            tot_hi += cr_hi
        rows.append(f"{bid:4s} {label:34s} cpu {s if s else '-':>6} ovh {over if over is not None else '-':>3}  "
                    f"{frames:3d} fr  {steady:5.2f} s/fr ({analog})  box {box / 60:5.1f} min  {cr:5.1f} cr  "
                    f"(upper {cr_hi:5.1f})")
    print("\n".join(rows))
    print(f"TOTAL as listed in beats.list {tot:.0f} credits (upper bound {tot_hi:.0f}) at {CREDITS_PER_HOUR:.0f} credits per GPU-hour")


if __name__ == "__main__":
    main()
