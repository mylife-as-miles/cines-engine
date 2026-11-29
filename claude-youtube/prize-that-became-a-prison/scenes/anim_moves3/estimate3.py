"""GPU cost of the plate shots' camera moves, from this machine's CPU checks scaled by package 2's real GPU times.

    python3 scenes/anim_moves3/estimate3.py [--json out/anim_moves3/estimate.json]

Method (CPU measurement scaled by a calibration, as scenes/anim_moves/estimate.py):
- calibration: package 2's eight camera-move blends were measured on this CPU at their final settings (128 spp,
  adaptive; out/anim_moves/logs/measure_M*.log: sampling cpu-s at 1080p) and rendered on the RTX PRO 6000 (box seconds
  per frame with two Cycles processes per card, design/GPU_PACKAGE_2.md). A least-squares line
  box_s = a + b * cpu_s is fitted over the eight (a: the per-frame cost that does not scale with sampling).
- a shot's sampling cost here: check3.py's middle frame at 12 samples and 480x270, less the same frame at 1 sample,
  in CPU seconds of all threads, scaled to 1920x1080: x = cpu-s per sample at 1080p.
- 32 spp + OptiX: at 32 samples adaptive sampling barely stops a pixel early, so the cost is 32 * x * f, f the measured
  32-sample/12-sample per-sample factor (spp_ratio.py on package 2 blends), through the same line. OptiX denoising is
  taken as no slower than OIDN (kept inside a).
- 128 spp + OIDN (for comparison): 32-sample cost times R, the measured 128/32 sampling ratio at the nearest adaptive
  threshold (adaptive sampling stops converged pixels early: R ~1.6 at 0.03, ~4 at 0.012).
- overhead: one warm-up per blend (scene build, textures; package 2's probe saw 2-15 s first frames), kernels for each
  new Cycles feature set (about 100 s each), box setup (about 8 credits). 98 credits per GPU-hour.
"""
import argparse
import glob
import json
import os
import re
import math
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan as PL  # noqa: E402

GPU_PKG2 = {"M5": 1.57, "M6": 3.37, "M2": 4.46, "M4": 1.33, "M7": 2.98, "M8": 1.27, "M1": 6.10, "M3": 2.70}
PKG2_LOGS = os.path.join(PL.PROD, "out", "anim_moves", "logs")
RATE = 98.0
WARM_S = 10.0          # per blend
KERNEL_S = 4 * 100.0   # feature sets: volumes, motion blur, hair/points, the rain's geometry nodes
SETUP_CREDITS = 8.0
R_DEFAULT = 2.5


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
        txt = open(os.path.join(PKG2_LOGS, f"measure_{sid}.log")).read()
        m = re.search(r"sampling (\d+) cpu-s at \S+ -> (\d+) cpu-s", txt)
        cal.append((sid, int(m.group(2)), gpu))
    A, B = fit([c[1] for c in cal], [c[2] for c in cal])
    resid = [(sid, gpu, A + B * x) for sid, x, gpu in cal]
    ratios, f32 = [], []
    rlog = os.path.join(PL.OUT, "logs", "ratio.log")
    if os.path.exists(rlog):
        for line in open(rlog):
            if line.startswith("RATIO "):
                r = json.loads(line[6:])
                ratios.append((r["threshold"], r["ratio"]))
                sid = os.path.splitext(os.path.basename(r["blend"]))[0]
                p = os.path.join(PL.OUT, "calib", "timing", f"{sid}.json")
                if os.path.exists(p):
                    x = json.load(open(p))["shots"][sid]["sampling_cpu_1080_per_spp"]
                    f32.append(r["sampling_32"] * 16 / (32 * x))
    F32 = statistics.median(f32) if f32 else 1.05
    F32 = max(F32, 1.0)

    def R_at(th):
        if not ratios:
            return R_DEFAULT
        near = min(abs(math.log(t[0]) - math.log(max(th, 1e-4))) for t in ratios)
        return statistics.median([r for t, r in ratios if abs(math.log(t) - math.log(max(th, 1e-4))) <= near + 0.05])
    timing, thresholds = {}, {}
    for p in glob.glob(os.path.join(PL.OUT, "check", "timing", "*.json")):
        for sid, t in json.load(open(p))["shots"].items():
            timing[sid] = t
    for p in glob.glob(os.path.join(PL.OUT, "moves", "*.json")):
        r = json.load(open(p))
        th = json.loads(r["captured"]) if isinstance(r["captured"], str) else r["captured"]
        for s in r["shots"]:
            thresholds[s["id"]] = th.get("adaptive_threshold", 0.03)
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
        cpu32 = 32 * x * F32
        th = thresholds.get(s["id"], 0.03)
        R = R_at(th)
        b32 = A + B * cpu32
        b128 = A + B * cpu32 * R
        c128, c32 = n * b128 / 3600 * RATE, n * b32 / 3600 * RATE
        tot["frames"] += n
        tot["s128"] += n * b128
        tot["s32"] += n * b32
        rows.append(dict(id=s["id"], stage=s["stage"], camera=s["camera"], frames=n, cpu_s_per_spp_1080=x,
                         cpu_s_32_1080=round(cpu32), adaptive_threshold=th, r_128_32=round(R, 2),
                         box_s_per_frame_128=round(b128, 2), box_s_per_frame_32=round(b32, 2),
                         credits_128=round(c128, 2), credits_32=round(c32, 2)))
    over_s = len(blends) * WARM_S + KERNEL_S
    over = over_s / 3600 * RATE
    total128 = tot["s128"] / 3600 * RATE + over + SETUP_CREDITS
    total32 = tot["s32"] / 3600 * RATE + over + SETUP_CREDITS
    # the probe: one middle frame per shot at 32 spp, every blend opened once, kernels built (its frames are kept)
    probe = (sum(r["box_s_per_frame_32"] for r in rows) + len(blends) * WARM_S + KERNEL_S) / 3600 * RATE
    probe32 = (sum(r["box_s_per_frame_128"] for r in rows) + len(blends) * WARM_S) / 3600 * RATE
    out = dict(method="CPU measurement (check3.py: 12 spp at 480x270 -> cpu-s per sample at 1080p; x32 for 32 spp) "
                      "through a line fitted to package 2's measured GPU seconds per frame against the same CPU "
                      "measurement of its eight blends at 128 spp",
               fit=dict(a=round(A, 3), b=round(B, 6), shots=[dict(id=s, gpu=g, fit=round(f, 2)) for s, g, f in resid]),
               f32=round(F32, 3), spp_ratios_128_over_32=[(round(t, 3), round(r, 2)) for t, r in ratios],
               overhead=dict(blends=len(blends), warm_s=WARM_S, kernel_s=KERNEL_S, credits=round(over, 1),
                             setup_credits=SETUP_CREDITS),
               frames=tot["frames"], gpu_hours_128=round(tot["s128"] / 3600, 2), gpu_hours_32=round(tot["s32"] / 3600, 2),
               credits_128=round(total128, 1), credits_32=round(total32, 1),
               probe_credits_32=round(probe, 1), probe_extra_credits_128=round(probe32, 1),
               missing=missing, shots=rows)
    json.dump(out, open(a.json, "w"), indent=1)
    print(f"ESTIMATE fit box_s = {A:.3f} + {B:.6f} cpu_s  over {[(s, g, round(f, 2)) for s, g, f in resid]}")
    print(f"ESTIMATE 32-spp factor {F32:.2f}; 128/32 ratios by threshold {ratios}")
    print(f"ESTIMATE {len(rows)} shots measured ({len(missing)} missing {missing[:8]}), {tot['frames']} frames, "
          f"{len(blends)} blends")
    print(f"ESTIMATE 128 spp + OIDN: {tot['s128'] / 3600:.2f} GPU-h = {tot['s128'] / 3600 * RATE:.0f} credits "
          f"+ {over:.0f} warm-ups/kernels + {SETUP_CREDITS:.0f} setup = {total128:.0f}")
    print(f"ESTIMATE 32 spp + OptiX: {tot['s32'] / 3600:.2f} GPU-h = {tot['s32'] / 3600 * RATE:.0f} credits "
          f"+ {over:.0f} + {SETUP_CREDITS:.0f} = {total32:.0f}")
    print(f"ESTIMATE probe (one middle frame per shot, 32 spp + OptiX, kernels built): {probe:.0f} credits; the same "
          f"probe again at 128 spp on the same box: +{probe32:.0f}")


if __name__ == "__main__":
    main()
