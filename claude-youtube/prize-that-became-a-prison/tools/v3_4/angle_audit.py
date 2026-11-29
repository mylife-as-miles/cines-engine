#!/usr/bin/env python3
"""The 30-degree rule, checked on an edit list: every cut should move to a new angle (another camera, another
picture) or change the shot size clearly. A cut between two shots of the same camera at about the same size reads as
a jump cut, a mistake (the author's references of 29 Nov 2026: 60 Second Film School, ep. 6).

usage: angle_audit.py design/edit/EDL_v3_3.json  -> one line per cut that breaks the rule
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
orig = {s["id"]: s for ch in json.load(open(ROOT / "design/edit/cut_v3.json"))["chapters"] for s in ch["shots"]}
# the GPU renders are real camera moves of these stage cameras (design/GPU_PACKAGE_2.md: the shots each replaced)
RENDER_OF = {"M1": "05-05", "M2": "07-08", "M3": "07-11b", "M4": "08-16", "M5": "07-14", "M6": "07-18", "M7": "00-26",
             "M8": "00-23"}
SIZE_CHANGE = 1.4          # a cut on the same camera passes if the framing tightens or widens by this much


_W = {}


def width(f):
    if f not in _W:
        import subprocess
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width",
                              "-of", "csv=p=0", str(ROOT / f)], capture_output=True, text=True).stdout.strip()
        _W[f] = float(out or 1920)
    return _W[f]


def angle(src):
    """(what camera the picture is from, how wide the frame is, 1.0 = the camera's full frame) at the start and end"""
    k = src.get("kind")
    if k == "plate":
        z = src.get("zoom") or [1.0, 1.0]
        return f"{src['stage']}/{src['camera']}", 1 / z[0], 1 / z[-1]
    if k == "clip":
        name = str(src.get("clip") or Path(str(src.get("file"))).stem)
        r = name.replace("R-", "")
        if r in RENDER_OF:                       # a render is the same camera as the plate it replaced
            name = orig.get(RENDER_OF[r], {}).get("plate", name)
        full = width(src["file"])
        c0, c1 = src.get("crop"), src.get("crop1") or src.get("crop")
        w0 = (c0[2] / full) if c0 else 1.0
        w1 = (c1[2] / full) if c1 else w0
        return name, w0, w1
    if k == "photo":
        z = src.get("zoom") or [1.0, 1.0]
        return "photo:" + Path(str(src.get("photo") or src.get("file"))).name, 1 / z[0], 1 / z[-1]
    if k == "screen":
        z = src.get("zoom") or [1.0, 1.0]
        return "screen:" + Path(str(src.get("plate"))).stem, 1 / z[0], 1 / z[-1]
    if k == "piece":
        return "piece:" + str(src.get("name")), 1.0, 1.0
    return f"{k}:{src.get('name') or src.get('ground')}", 1.0, 1.0


def main(path):
    e = json.load(open(path))
    shots = e["shots"]
    bad = 0
    for a, b in zip(shots, shots[1:]):
        ka, _, wa = angle(a["source"])
        kb, wb, _ = angle(b["source"])
        if ka != kb or ka.startswith("piece:"):
            continue
        ratio = max(wa, wb) / max(1e-6, min(wa, wb))
        if ratio < SIZE_CHANGE:
            bad += 1
            print(f"{b['start_tc']:>8}  {a['id']} -> {b['id']}  same camera {ka}  size x{ratio:.2f}")
    print(f"{bad} same-angle cuts of {len(shots) - 1}")


if __name__ == "__main__":
    main(sys.argv[1])
