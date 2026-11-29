"""Forecast the full run from what the box has measured (the probe, or a run in progress). Needs only Python 3.

    python3 forecast.py --out out_32_OPTIX [--list moves3.list] [--per-gpu 2] [--ngpu 1] [--rate 98]

Reads every FRAME and WARM line under <out>/logs. A process's frame time with PER_GPU processes sharing one card is
about PER_GPU times the card's time per frame, so box seconds per frame = median frame time / PER_GPU. Shots with no
measured frame are scaled from the local estimate (estimate.json in the package) by the median ratio of measured to
estimated over the shots that have one. Each blend costs one warm-up per worker that opens it (WARM lines).
"""
import argparse
import glob
import json
import os
import re
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--list", default=os.path.join(HERE, "moves3.list"))
    ap.add_argument("--per-gpu", type=int, default=2)
    ap.add_argument("--ngpu", type=int, default=1)
    ap.add_argument("--rate", type=float, default=98.0, help="credits per GPU-hour")
    ap.add_argument("--estimate", default=os.path.join(HERE, "estimate.json"))
    a = ap.parse_args()
    shots = []
    for line in open(a.list):
        line = line.split("#", 1)[0].split()
        if len(line) == 4:
            shots.append((line[0], line[1], int(line[2]), int(line[3])))
    times, warms = {}, {}
    for p in glob.glob(os.path.join(a.out, "logs", "*", "worker_*.log")):
        for line in open(p, errors="replace"):
            m = re.match(r"FRAME (\S+) (\d+)\s+([\d.]+) s", line)
            if m:
                times.setdefault(m.group(1), []).append(float(m.group(3)))
            m = re.match(r"WARM (\S+) ([\d.]+) s", line)
            if m:
                warms.setdefault(m.group(1), []).append(float(m.group(2)))
    est = {}
    if os.path.exists(a.estimate):
        est = {r["id"]: r for r in json.load(open(a.estimate))["shots"]}
    key = "box_s_per_frame_128" if "_128_" in os.path.basename(a.out.rstrip("/")) + "_" else "box_s_per_frame_32"
    ratios = []
    for sid, ts in times.items():
        if sid in est and est[sid].get(key):
            ratios.append(statistics.median(ts) / a.per_gpu / est[sid][key])
    ratio = statistics.median(ratios) if ratios else 1.0
    total_left = total_all = 0.0
    rows = []
    for sid, blend, first, last in shots:
        n = last - first + 1
        d = os.path.join(a.out, "frames", sid)
        done = len([f for f in os.listdir(d) if re.match(r"^\d{4}\.png$", f)]) if os.path.isdir(d) else 0
        if sid in times:
            per = statistics.median(times[sid]) / a.per_gpu
            how = f"measured ({len(times[sid])})"
        elif sid in est:
            per = est[sid][key] * ratio
            how = f"estimate x {ratio:.2f}"
        else:
            per = None
            how = "unknown"
        left = (n - done) * per if per is not None else 0.0
        total_left += left
        total_all += n * per if per is not None else 0.0
        rows.append((sid, n, done, per, left, how))
        print(f"{sid:8s} {done:4d}/{n:4d} frames  {per if per is not None else float('nan'):6.2f} box-s/frame  "
              f"{left / 60:6.1f} min left  {how}")
    blends = {b for _, b, _, _ in shots}
    warm = statistics.median([w for ws in warms.values() for w in ws]) if warms else 15.0
    warm_box = len(blends) * warm * 1.0 / a.ngpu
    left_h = (total_left / a.ngpu + warm_box) / 3600.0
    all_h = (total_all / a.ngpu + warm_box) / 3600.0
    print(f"FORECAST {a.out}: {len(shots)} shots, {len(blends)} blends; measured/estimate ratio {ratio:.2f} over "
          f"{len(ratios)} shots; warm-up {warm:.1f} s per blend")
    print(f"FORECAST whole run {all_h:.2f} GPU-h = {all_h * a.rate:.0f} credits; still to render {left_h:.2f} GPU-h = "
          f"{left_h * a.rate:.0f} credits (at {a.rate:g} per GPU-hour, {a.per_gpu} processes per card; box setup extra)")


if __name__ == "__main__":
    main()
