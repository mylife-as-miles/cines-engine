"""GPU cost estimate for the camera-move shots from this machine's CPU measurements (measure_all.sh), calibrated on the
three calibration shots that were measured here the same way AND rendered on the RTX PRO 6000.

    python3 scenes/anim_moves/estimate.py [--json out/anim_moves/estimate.json]

Calibration (28 Nov, out/anim_tests: logs/measure_*.log here, gpu_lean/out/logs on the box, Cycles, OptiX, 2 Blender
processes on one RTX PRO 6000):
  shot           CPU sampling at 1080p 128 spp   box, steady state per process   box per frame (2 processes)
  A typing       2794 cpu-s                       5.05 s                          2.53 s  -> 0.00090 box-s per cpu-s
  B walk         2193 cpu-s                       5.6 s                           2.80 s  -> 0.00128
  C corridor     5893 cpu-s                       15.5 s                          7.75 s  -> 0.00132
Each process's first frame took 14-118 s (kernels for a new feature set, scene build, textures).

Model: box seconds per frame = k x (CPU sampling seconds at 1080p), k = 0.0013 (B and C: volumes, figures; the
camera-move shots all carry haze or mist), with A's 0.0009 as the low end; plus per shot about 30 s of wall time
while both workers open the file and build it, plus twice about 110 s for kernels of a new feature set
(OptiX compiles per combination of volumes, points and motion blur). 98 credits per GPU-hour.
The per-frame overhead (CPU sync at render subdivision, measured at 1 sample) is reported beside it: a frame's sync
runs while the other worker on the card samples, so it only costs GPU time if it is longer than the sampling.
"""
import argparse
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.dirname(os.path.dirname(HERE))
LOGS = os.path.join(PROD, "out", "anim_moves", "logs")
FRAMES = {"M1": 212, "M2": 188, "M3": 140, "M4": 260, "M5": 212, "M6": 260, "M7": 140, "M8": 140, "M6U": 164}
K, K_LOW = 0.0013, 0.0009
PER_SHOT_S = 30.0
KERNEL_S = 2 * 110.0
RATE = 98.0 / 3600.0
# measured steady-state CPU-to-box ratio of the overhead: A's 24 cpu-s of sync fitted inside a 5.05 s frame
SYNC_RATIO = 0.2


def parse(sid):
    path = os.path.join(LOGS, f"measure_{sid}.log")
    if not os.path.exists(path):
        return None
    txt = open(path).read()
    m = re.search(r"per-frame overhead (\d+) cpu-s \(wall (\d+) s\); sampling (\d+) cpu-s at \S+ -> (\d+) cpu-s", txt)
    if not m:
        return None
    return dict(overhead_cpu=int(m.group(1)), overhead_wall=int(m.group(2)), sampling_small=int(m.group(3)),
                sampling_1080=int(m.group(4)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=os.path.join(PROD, "out", "anim_moves", "estimate.json"))
    ap.add_argument("--ids", default="M1,M2,M3,M4,M5,M6,M7,M8")
    a = ap.parse_args()
    rows, tot, tot_low, tot_f = [], 0.0, 0.0, 0
    print(f"{'shot':5s} {'frames':>6s} {'sync cpu-s':>10s} {'sampling cpu-s':>14s} {'box s/frame':>11s} "
          f"{'box min':>7s} {'credits':>8s} {'(low)':>6s}  note")
    for sid in a.ids.split(","):
        m = parse(sid)
        if m is None:
            print(f"{sid:5s} not measured")
            continue
        n = FRAMES[sid]
        per = K * m["sampling_1080"]
        sync_box = SYNC_RATIO * m["overhead_cpu"]
        note = ""
        if sync_box > per * 2:          # two workers per card: sync hides behind the other's sampling up to ~2x
            per = sync_box / 2
            note = "sync-bound"
        box = n * per + PER_SHOT_S
        box_low = n * K_LOW * m["sampling_1080"] + PER_SHOT_S
        cr, cr_low = box * RATE, box_low * RATE
        tot += cr
        tot_low += cr_low
        tot_f += n
        rows.append(dict(id=sid, frames=n, **m, box_s_per_frame=round(per, 2), box_s=round(box), credits=round(cr, 1),
                         credits_low=round(cr_low, 1), note=note))
        print(f"{sid:5s} {n:6d} {m['overhead_cpu']:10d} {m['sampling_1080']:14d} {per:11.2f} {box / 60:7.1f} "
              f"{cr:8.1f} {cr_low:6.1f}  {note}")
    kern = KERNEL_S * RATE
    print(f"{'all':5s} {tot_f:6d} {'':10s} {'':14s} {'':11s} {'':7s} {tot + kern:8.1f} {tot_low + kern:6.1f}  "
          f"incl. {kern:.1f} for kernel builds; box start, setup and copying home are extra")
    json.dump(dict(model=dict(k=K, k_low=K_LOW, per_shot_s=PER_SHOT_S, kernel_s=KERNEL_S, credits_per_hour=98),
                   shots=rows, total_credits=round(tot + kern, 1), total_credits_low=round(tot_low + kern, 1),
                   frames=tot_f), open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
