"""The title card. Through a door left ajar the moving light of a television falls on a wall: letters stand in the plaster, but it only
ever shows pieces of them. It goes off. Then low winter sun comes through a window and lies along the same wall, and the title can be read.

    <gfx python> gfx/wall/title.py still [wall|snow] T out.png [--size 1920x1080]
    <gfx python> gfx/wall/title.py clip  [wall|snow] out.mp4 [--size 1280x720] [--from 0] [--to 8]
"""
import sys
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import film as F  # noqa: E402
import relief as R  # noqa: E402

LINES = ["THE MURDER", "THAT WAS NEVER", "FICTION"]
SECONDS = 9.0
_w = {}


def wall(t, w=1920, h=1080, frame=0, off=3.1, dawn=3.5, both=False):
    """t in seconds. The television is switched off at `off`; from `dawn` the sun comes round the edge of the window."""
    from wall import Wall
    s = _w.setdefault("wall", None) or _w.update(wall=Wall(LINES)) or _w["wall"]; n = 20 if h > 800 else 16
    tv = F.television(t) * (1.0 if t < off or both else float(np.exp(-(t - off) * 26)) * .5); g = F.ease(dawn, dawn + 2.4, t) if not both else 1.0; u = t / SECONDS
    d = .05 * np.sin(t * .8) + .020 * t; L = s.radiance(t, tv * 11, 2.3 * g, night=1.0, shift=-.95 * (1 - F.ease(dawn - .1, dawn + 2.9, t)) if not both else -.20, gap=(-1.10 + d, -.78 + d))
    cam = R.Cam((-.60 + .20 * u, -.17 + .03 * u, 2.44 - .10 * u), (-.015 + .03 * u, .005, 0), 38)
    return F.finish(cam.view(L, s.H, s.cell, w, h, n, 2.8, 38, seed=frame + 1), frame, ev=-.1, grain=.008)


def snow(t, w=1920, h=1080, frame=0, off=3.1, dawn=3.5, both=False):
    from snow import Snow
    s = _w.setdefault("snow", None) or _w.update(snow=Snow(LINES)) or _w["snow"]; n = 20 if h > 800 else 16; u = t / SECONDS
    tv = F.television(t, 4, 1) * (1.0 if t < off or both else float(np.exp(-(t - off) * 26)) * .5); g = F.ease(dawn, dawn + .5, t) if not both else 1.0
    L = s.radiance(t, tv * 4.2, 34 * g); cam = R.Cam((-.36 + .22 * u, -3.35 + .12 * u, 2.72), (.06, -.16, 0), 42, up=(0, 0, 1))
    a = s.flakes(cam.view(L, s.H, s.cell, w, h, n, 4.0, 42, seed=frame + 1, walk=.8), cam, t, tv * 4.2, 34 * g, 42, 4.0); return F.finish(a, frame, ev=-.55, grain=.008)


if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d; fn = dict(wall=wall, snow=snow)[a[1]]
    if a[0] == "still":
        w, h = (int(q) for q in opt("--size", "1920x1080").split("x")); F.still(fn(float(a[2]), w, h, 0, both="--both" in a), a[3])
    else:
        w, h = (int(q) for q in opt("--size", "1280x720").split("x")); t0 = float(opt("--from", 0)); F.clip(fn, float(opt("--to", SECONDS)) - t0, a[2], (w, h), t0)
