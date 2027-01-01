"""1.08a: the house from across the road, filmed from a street picture that is wider than the frame and a second one in which the
camera looks through the parked car, so that nothing smears beside it as the camera goes round.

    OVER=1.15 ...            scenes/shoot.py -- drive_night upstairs_mist out/stages/drive_night/wide/final_upstairs_mist_wide.png --res 1472x720 --deliver 2208x1080 ...
    OVER=1.15 GHOST=red ...                                                            .../wide/final_upstairs_mist_back_wide.png

    <gfx python> scenes/stages/drive_night_up.py crop                      # the middle, printed: out/stages/drive_night/final_upstairs_mist{,_graded}.png and its numbers
    <gfx python> scenes/stages/drive_night_up.py still U[,U] out.png[,..]  # pictures of the move, U = 0..1, printed
    <gfx python> scenes/stages/drive_night_up.py final [out.mp4]           # the clip: 61 pictures and a second more
"""
import ast
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "edit"), str(ROOT.parent / "521-days-missing" / "tools")]
import cv2  # noqa: E402
import numpy as np  # noqa: E402

WIDE = ROOT / "out/stages/drive_night/wide"
NAME = "final_upstairs_mist"
CUT, TAIL = 61, 24
# six per cent nearer and three degrees round within the cut; the second after it goes on slowing down
MOVE = dict(arc=3.8, dolly=7.5, mid=0.5, hold=[0.5, 0.32], frame=5.5)


def grade():
    return next(ast.literal_eval(n.value) for n in ast.parse((ROOT / "scenes/shoot.py").read_text()).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "GRADE")


def luma(path):
    q = cv2.imread(str(path)) @ np.array((.0722, .7152, .2126))
    return f"graded luma mean {q.mean():.1f}, under 12: {(q < 12).mean() * 100:.0f} %"


def crop():
    p = cv2.imread(str(WIDE / f"{NAME}_wide.png"))
    m, o = (p.shape[1] - 1920) // 2, ROOT / "out/stages/drive_night" / NAME
    cv2.imwrite(f"{o}.png", p[:, m:-m])
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{o}.png", "-vf", grade(), f"{o}_graded.png"], check=True)
    print(o.name, luma(f"{o}_graded.png"))


def camera():
    import dolly as D
    a, b = (cv2.cvtColor(cv2.imread(str(WIDE / f"{NAME}{t}_wide.png")), cv2.COLOR_BGR2RGB) for t in ("", "_back"))
    (z, meta), (z0, _) = (D.load(WIDE, f"{NAME}{t}_wide") for t in ("", "_back"))
    c = D.Dolly(a, z, meta, MOVE, back=D.beyond(z, b, z0))
    m = (a.shape[1] - 1920) // 2
    print("UP", c.info, flush=True)
    return lambda u: np.ascontiguousarray(c.frame(float(u))[:, m:m + 1920])


def main(a):
    if a[0] == "crop":
        return crop()
    import halo
    see = camera()
    if a[0] == "still":
        for u, o in zip(a[1].split(","), a[2].split(",")):
            q = halo.halo(see(u))
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-i", "-", "-vf", grade(), "-frames:v", "1", o], input=q.tobytes(), check=True)
            print(o, luma(o))
        return
    import moves
    import drive_night_move as mv
    out = os.path.abspath(a[1] if len(a) > 1 else str(ROOT / "out/clips/1.08a.mp4"))
    n = mv.roll((see(u).astype(np.uint16) * 257 for u in moves.curve(CUT + TAIL)), (1920, 1080), out, "null")
    print("UP film", out, n, "pictures")


if __name__ == "__main__":
    main(sys.argv[1:])
