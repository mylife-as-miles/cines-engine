"""GPU cost of the plate shots' camera moves, from this machine's CPU checks scaled by package 2's real GPU times.

    python3 scenes/anim_moves3/estimate3.py [--json out/anim_moves3/estimate.json]

Method (CPU measurement scaled by a calibration, as scenes/anim_moves/estimate.py):
- x = a shot's sampling cost on this CPU: check3.py's middle frame at 12 samples and 480x270, less the same frame at 1
  sample, in CPU seconds (all threads), scaled to 1920x1080 and divided by 12: cpu-s per sample at 1080p.
- calibration: the same measurement on package 2's eight camera-move blends (out/anim_moves/blend/M1..M8), against
  their measured box seconds per frame on the RTX PRO 6000 (two Cycles processes per card, 128 spp, OIDN;
  design/GPU_PACKAGE_2.md). A least-squares line box_s = a + b * x (a >= 0) is fitted over the eight.
- 32 spp + OptiX denoiser: the sampling part divided by R, the measured ratio of 128-sample to 32-sample sampling cost
  on the same frames (spp_ratio.py: adaptive sampling stops converged pixels early, so R < 4); the per-frame part a
  kept (OptiX denoising is no slower than OIDN).
- per blend: one warm-up per worker (scene build, textures; package 2's probe: first frames 2-15 s outside kernel
  builds), counted once per blend since the two workers on a card open it together; kernels for each new Cycles
  feature set (about 100 s each, package 2 saw three); box setup about 10 credits. 98 credits per GPU-hour.
"""
import argparse
import glob
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan as PL  # noqa: E402

GPU_PKG2 = {"M5": 1.57, "M6": 3.37, "M2": 4.46, "M4": 1.33, "M7": 2.98, "M8": 1.27, "M1": 6.10, "M3": 2.70}
RATE = 98.0
WARM_S = 10.0          # per blend
KERNEL_S = 4 * 100.0   # feature sets: volumes, motion blur, hair/points, the rain's geometry nodes
SETUP_CREDITS = 10.0
R_DEFAULT = 3.0


def fit(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    if a < 0:
        a, b = 0.0, sum(x * y for x, y in zip(xs, ys)) / sum(x * x for x in xs)
    return a, b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=os.path.join(PL.OUT, "estimate.json"))
    a = ap.parse_args()
    cal = []
    for sid, gpu in GPU_PKG2.items():
        p = os.path.join(PL.OUT, "calib", "timing", f"{sid}.json")
        if os.path.exists(p):
            t = json.load(open(p))["shots"][sid]
            cal.append((sid, t["sampling_cpu_1080_per_spp"], gpu))
    if len(cal) < 3:
        raise SystemExit(f"only {len(cal)} calibration shots measured")
    A, B = fit([c[1] for c in cal], [c[2] for c in cal])
    resid = [(sid, gpu, A + B * x) for sid, x, gpu in cal]
    ratios = []
    rlog = os.path.join(PL.OUT, "logs", "ratio.log")
    if os.path.exists(rlog):
        for line in open(rlog):
            if line.startswith("RATIO "):
                ratios.append(json.loads(line[6:])["ratio"])
    R = statistics.median(ratios) if ratios else R_DEFAULT
    timing = {}
    for p in glob.glob(os.path.join(PL.OUT, "check", "timing", "*.json")):
        for sid, t in json.load(open(p))["shots"].items():
            timing[sid] = t
    rows = []
    tot = dict(frames=0, s128=0.0, s32=0.0)
    blends = set()
    missing = []
    for s in PL.shots():
        t = timing.get(s["id"])
        n = s["last"]
        blends.add((s["stage"], s["camera"]))
        if t is None or "sampling_cpu_1080_per_spp" not in t:
            missing.append(s["id"])
            continue
        x = t["sampling_cpu_1080_per_spp"]
        b128 = A + B * x
        b32 = A + B * x / R
        c128, c32 = n * b128 / 3600 * RATE, n * b32 / 3600 * RATE
        tot["frames"] += n
        tot["s128"] += n * b128
        tot["s32"] += n * b32
        rows.append(dict(id=s["id"], stage=s["stage"], camera=s["camera"], frames=n, cpu_s_per_spp_1080=x,
                         box_s_per_frame_128=round(b128, 2), box_s_per_frame_32=round(b32, 2),
                         credits_128=round(c128, 2), credits_32=round(c32, 2)))
    over_s = len(blends) * WARM_S + KERNEL_S
    over = over_s / 3600 * RATE
    total128 = tot["s128"] / 3600 * RATE + over + SETUP_CREDITS
    total32 = tot["s32"] / 3600 * RATE + over + SETUP_CREDITS
    # the probe: one middle frame per shot, every blend opened once, kernels built
    probe = (sum(r["box_s_per_frame_128"] for r in rows) + len(blends) * WARM_S + KERNEL_S) / 3600 * RATE
    probe32 = (sum(r["box_s_per_frame_32"] for r in rows) + len(blends) * WARM_S) / 3600 * RATE
    out = dict(method="CPU measurement (check3.py, 12 spp, 480x270) scaled by a fit to package 2's measured GPU "
                      "seconds per frame (same CPU measurement on its eight blends)",
               fit=dict(a=round(A, 3), b=round(B, 5), shots=[dict(id=s, gpu=g, fit=round(f, 2)) for s, g, f in resid]),
               spp_ratio_128_over_32=round(R, 2), spp_ratios=[round(r, 2) for r in ratios],
               overhead=dict(blends=len(blends), warm_s=WARM_S, kernel_s=KERNEL_S, credits=round(over, 1),
                             setup_credits=SETUP_CREDITS),
               frames=tot["frames"], gpu_hours_128=round(tot["s128"] / 3600, 2), gpu_hours_32=round(tot["s32"] / 3600, 2),
               credits_128=round(total128, 1), credits_32=round(total32, 1),
               probe_credits_128=round(probe, 1), probe_extra_credits_32=round(probe32, 1),
               missing=missing, shots=rows)
    json.dump(out, open(a.json, "w"), indent=1)
    print(f"ESTIMATE fit box_s = {A:.3f} + {B:.5f} x  over {[(s, g, round(f, 2)) for s, g, f in resid]}")
    print(f"ESTIMATE 128/32 sampling ratio R = {R:.2f} ({[round(r, 2) for r in ratios]})")
    print(f"ESTIMATE {len(rows)} shots measured ({len(missing)} missing {missing[:8]}), {tot['frames']} frames, "
          f"{len(blends)} blends")
    print(f"ESTIMATE 128 spp + OIDN: {tot['s128'] / 3600:.2f} GPU-h = {tot['s128'] / 3600 * RATE:.0f} credits "
          f"+ {over:.0f} warm-ups/kernels + {SETUP_CREDITS:.0f} setup = {total128:.0f}")
    print(f"ESTIMATE 32 spp + OptiX: {tot['s32'] / 3600:.2f} GPU-h = {tot['s32'] / 3600 * RATE:.0f} credits "
          f"+ {over:.0f} + {SETUP_CREDITS:.0f} = {total32:.0f}")
    print(f"ESTIMATE probe (one middle frame per shot, 128 spp): {probe:.0f} credits; the same probe again at 32 spp "
          f"on the same box: +{probe32:.0f}")


if __name__ == "__main__":
    main()
