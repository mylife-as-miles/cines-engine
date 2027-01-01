"""0.04a: the landing with the patrol car's blue going slowly over banister, wall and door, filmed by a camera that rises (the
editor's depth camera, edit/moves.py), so that the banister moves against the door.

    SWEEP=1 LAYERS_DIR=<layers> heavy <bpy python> -I scenes/shoot.py -- shared_hall landing_police <dummy.png> --res 1280x720 --spp 24 --nograde
    heavy <graphics python> scenes/stages/shared_hall_sweep.py <base layers.npz> <sweep layers.npz> <picture.png> <out.mp4> [--seconds 6.1] [--amount 1.0] [--sheet out.png]

<picture.png> is the final without blue (out/stages/shared_hall/final_landing_police.png, its depth beside it). The blue of every
place of the two lamps is carried along as an amount, three to a picture, and laid on after the move.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path[:0] = [HERE, os.path.join(ROOT, "edit")]
import cv2  # noqa: E402
import numpy as np  # noqa: E402

import drive_night_move as mv  # noqa: E402

W, H, FPS = 1920, 1080, 24
TOP = 110.0                                                                                   # the most a place of a lamp may add, of 255


def printed(lin, lut):
    """Scene light as the film sees it, before the print: 8 bit rgb at the film's size."""
    enc = (np.clip((np.log2(np.maximum(lin, 2.0 ** mv.LO)) - mv.LO) / (mv.HI - mv.LO), 0, 1) * 65535 + 0.5).astype(np.uint16)
    h, w = lin.shape[:2]
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{w}x{h}", "-i", "-", "-vf", f"lut3d=file={lut}:interp=tetrahedral,scale={W}:{H}:flags=lanczos",
                        "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"], input=enc.tobytes(), stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(r, np.uint16).reshape(H, W, 3).astype(np.float32) / 257


def main(a):
    import depth
    import moves
    o = lambda k, d: a[a.index(k) + 1] if k in a else d
    base, blue, picture, out = a[0], a[1], os.path.abspath(a[2]), os.path.abspath(a[3])
    T, amount = float(o("--seconds", 6.1)), float(o("--amount", 1.0))
    mix = {q.split(":")[0]: float(q.split(":")[1]) for q in o("--mix", "blue:0,touch:0,rise_left:0.60,rise_right:0.20").split(",")}
    lut = mv.cube(os.path.join(tempfile.mkdtemp(prefix="sweep_"), "a.cube"))
    F, L = mv.Film([base], mix), mv.over([blue])
    lin = F.frame({})
    dark = printed(lin, lut)
    names = sorted(L)
    add, tint, weight = {}, np.zeros(3), 0.0
    for n in names:
        d = printed(lin + L[n], lut) - dark
        add[n] = np.clip(d[..., 2], 0, TOP)
        tint += d.reshape(-1, 3).sum(0)
        weight += d[..., 2].sum()
        print(f"  {n}: adds {add[n].mean():.1f} of blue, at most {np.percentile(add[n], 99.9):.0f}", flush=True)
    tint = np.clip(tint / weight, 0, 1).astype(np.float32)
    print("SWEEP colour of the light on these walls", tint.round(2), flush=True)
    rgb = cv2.imread(picture)[..., ::-1].copy()
    z, lens = depth.load(depth.find(picture, "landing"), (W, H))
    cut = json.load(open(os.path.join(ROOT, "edit", "cut.json")))
    shots = cut["shots"] if isinstance(cut, dict) else cut
    i = next(k for k, q in enumerate(shots) if q.get("id") == "0.04a")
    m = moves.spec(shots, i)
    hand = moves.of(moves.settings(), shots[i])
    print("SWEEP move", m, flush=True)
    cam = moves.Deep(rgb, m, (W, H), z, lens, back=depth.behind(picture, rgb, z, (W, H)), **{k: hand[k] for k in ("hold",) if k in hand})
    import dolly                                                                              # (moves has put its folder on the path)
    Rig, packs = type(cam.d), []
    for k in range(0, len(names), 3):
        q = [add[n] if n else np.zeros((H, W), np.float32) for n in (names[k:k + 3] + [None] * 3)[:3]]
        p = np.ascontiguousarray((np.sqrt(np.dstack(q) / TOP) * 255 + 0.5).astype(np.uint8))
        r = Rig(p, z, lens, cam.move, gl=cam.d.c, first=cam.d)
        r.zoom = cam.d.zoom
        packs.append((names[k:k + 3], r))
        print(f"  carried {names[k:k + 3]}", flush=True)
    n = int(round(T * FPS))
    U = moves.curve(n)
    mem = {}

    def frame(j):
        u, g = float(U[j]), mv.sweep(j / FPS, T, amount)
        s = np.zeros((H, W), np.float32)
        for ns, r in packs:
            ks = [g[v] for v in ns]
            p = r.frame(u).astype(np.float32) / 255
            s += sum((p[..., c] ** 2) * v for c, v in enumerate(ks)) * TOP
        s = cv2.GaussianBlur(s, (0, 0), 0.8)
        s = 150 * (1 - np.exp(-s / 150))                                                      # two beams on one place do not burn out
        mem["blue"] = s.mean()
        f = cam.d.frame(u).astype(np.float32)
        return np.clip(f + s[..., None] * tint * (1 - f / 255 * 0.55), 0, 255)
    if "--sheet" in a:
        t = []
        tmp = os.path.join(tempfile.mkdtemp(prefix="sweep_"), "f.png")
        for j in np.linspace(0, min(n - 1, 60), 12).astype(int):
            cv2.imwrite(tmp, (frame(j) + 0.5).astype(np.uint8)[..., ::-1])
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-vf", mv.grade() + ",scale=640:360:flags=area", tmp + ".g.png"], check=True)
            t.append(cv2.imread(tmp + ".g.png"))
            print(f"  {j / FPS:.2f} s blue {mem['blue']:.1f} mean {(t[-1] @ np.array((.0722, .7152, .2126))).mean():.1f}", flush=True)
        cv2.imwrite(o("--sheet", ""), np.vstack([np.hstack(t[k:k + 3]) for k in range(0, 12, 3)]))
        print("SWEEP sheet")
        return
    k = mv.roll(((frame(j) * 257).astype(np.uint16).copy(order="C") for j in range(n)), (W, H), out, "null", FPS, (W, H))
    print(f"SWEEP film {out}: {k} pictures")


if __name__ == "__main__":
    main(sys.argv[1:])
