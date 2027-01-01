"""Develop kept light layers again without rendering: change the strength of the gold, the lamp, the sky; put in a group that
was rendered by itself (ONLY=gold,tail).

    heavy <bpy python> -I scenes/stages/drive_night_mix.py -- out.png base.npz[,extra.npz...] gold:4,tail:0.4 [1920x1080] [exposure]

A later file's groups replace those of the same name. Writes out.png and out_graded.png as scenes/shoot.py does.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import drive_night_light as lt  # noqa: E402

GRADE = re.search(r'GRADE = \((.*?)\)\nCOLD', open(os.path.join(HERE, "..", "shoot.py")).read(), re.S).group(1)
GRADE = "".join(re.findall(r'"([^"]*)"', GRADE))


def mix(out, files, gains, deliver=None, exposure=0.0, **kw):
    L = {}
    for f in files:
        z = np.load(f)
        L.update({n: z[n].astype(np.float32) for n in z.files})
    print("MIX", {n: round(float(a.mean()), 4) for n, a in L.items()}, "with", gains, flush=True)
    d = lt.develop(L, gains, out, exposure, **kw)
    if deliver:
        big = out.replace(".png", ".big.png")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out, "-vf", f"scale={deliver.replace('x', ':')}:flags=lanczos,unsharp=5:5:0.35:5:5:0", big], check=True)
        os.replace(big, out)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out, "-vf", GRADE, out.replace(".png", "_graded.png")], check=True)
    return d


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    k = {q.split(":")[0]: float(q.split(":")[1]) for q in a[2].split(",") if ":" in q} if len(a) > 2 else {}
    mix(a[0], a[1].split(","), k, a[3] if len(a) > 3 and "x" in a[3] else None, float(a[4]) if len(a) > 4 else 0.0)
