#!/usr/bin/env python3
"""three_way.py: one picture that becomes three while a call is told (line 07.03): the other player's mother at her laptop
(real footage), the girl in the cellar from behind, the agents at their laptop (our own plates).

    FOOTAGE_SRC=<folders of the source clips> <gfx python> tools/three_way.py make OUT.mp4 [options]
    ... tools/three_way.py try OUT.jpg --at 0,110,130,189 [options]        a few finished frames under each other

  --frames 190        film frames (24 a second)
  --second 4.40       when the second picture starts to open, in seconds from the first frame ("the teenager")
  --third 5.42        when the third one starts to open ("the FBI")
  --open 0.95         how long an opening takes
  --gap 12            the black between two pictures, in pixels
  --line 1            strength of the thin line in the signal's orange that runs through all three (0: none)
  --light a,b,c       stops on each picture, to bring them to one level

At first the mother stands alone and fills the frame. Each new picture opens from the right edge while the others make room;
every picture keeps its subject in the middle of its panel and has its own slow push. Nothing flashes, slides over or fades.
The mother comes from the entry MOTHER in design/edit/footage.json, with the grade and print of all footage; the plates get
their own light from design/edit/tones.json and the same print. No words, no labels.
"""
import argparse, json, math, os, subprocess, sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import footage, tone
from footage import FPS, H, ROOT, TAGS, W

MOTHER = "v2-07-03a"
# picture, its tone, where its subject stands (share of the picture), the push from its opening to the end
GIRL = dict(plate="out/stages/basement_room/color_call_lit.png", tone="v2-07-04", at=(0.482, 0.62), push=(1.015, 1.065))
AGENTS = dict(plate="out/stages/call_room/color_listen.png", tone="v2-07-05", at=(0.512, 0.50), push=(1.015, 1.065))
MUM = dict(at=(0.525, 0.03), push=(1.012, 1.085))
SIGNAL = np.float32([1.0, 0.30, 0.03])                                   # linear, the film's one reserved colour


def soft(u):
    u = np.clip(u, 0, 1)
    return u * u * u * (u * (6 * u - 15) + 10)


def printed(rgb, stops):
    """A plate with its own light and the film's print, without grain: float RGB 0-255."""
    p = footage.film_print()
    x = (np.clip(rgb.astype(np.float32) / 255, 0, 1) ** 2.2 * 2.0 ** stops) ** (1 / 2.2)
    i = np.clip(x * 4096, 0, 4096)
    a = np.stack([np.interp(i[..., c], np.arange(4097), p["lut"][c]) for c in range(3)], -1).astype(np.float32)
    l = a @ np.float32([0.299, 0.587, 0.114])
    return (l[..., None] + (a - l[..., None]) * p["sat"]) * 255


def layout(t, o):
    """[x, width] of the three panels and the width that is black between them, at the time t."""
    a, b = soft((t - o.second) / o.open), soft((t - o.third) / o.open)
    g1, g2 = o.gap * min(1.0, 8 * a), o.gap * min(1.0, 8 * b)
    half, third = (W - o.gap) / 2, (W - 2 * o.gap) / 3
    w3 = third * b
    w2 = half * a + (third - half) * b
    w1 = W - w2 - w3 - g1 - g2
    x2 = w1 + g1
    return [(0.0, w1), (x2, w2), (x2 + w2 + g2, w3)], a, b


def panel(pic, x, w, zoom, at, sx):
    """The part of a picture (1920x1080, enlarged by zoom) that stands in the panel; sx is where its subject stands on the film."""
    x0, x1 = int(math.floor(x)), int(math.ceil(x + w))
    x1 = min(W, max(x1, x0 + 1))
    left, top = sx - at[0] * W * zoom, -at[1] * H * (zoom - 1)
    m = np.float32([[1 / zoom, 0, (x0 - left) / zoom + 0.5 / zoom - 0.5], [0, 1 / zoom, -top / zoom + 0.5 / zoom - 0.5]])
    r = cv2.warpAffine(pic, m, (x1 - x0, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    c = np.arange(x0, x1)
    edge = np.clip(c + 1 - x, 0, 1) * np.clip(x + w - c, 0, 1)
    return x0, x1, r * edge[None, :, None].astype(np.float32)


def wave(t, xs):
    """A calm line that breathes like speech on a wire: sums of slow waves, no beat and no recording."""
    env = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * (xs / 530 - 0.62 * t))) * (0.5 + 0.5 * np.sin(2 * np.pi * (xs / 211 + 0.35 * t) + 1.3))
    y = 0.6 * np.sin(2 * np.pi * (xs / 44.0 - 1.3 * t)) + 0.4 * np.sin(2 * np.pi * (xs / 71.0 - 0.8 * t) + 0.7)
    return y * env


def line(img, t, o, y0=0.935):
    """The signal: from the mother's hands to the end of the last panel that is open."""
    if o.line <= 0:
        return img
    grow = soft((t - o.second + 0.15) / (o.open + 0.25)), soft((t - o.third + 0.05) / (o.open + 0.1))
    if grow[0] <= 0:
        return img
    p, _, _ = layout(t, o)
    start = p[0][1] * 0.5
    end = p[0][1] + (p[1][1] + o.gap) * 1.0 * grow[0] if grow[1] <= 0 else W * 1.0 - (W - p[2][0]) * (1 - grow[1])
    xs = np.arange(0, W, dtype=np.float32)
    amp = 8.0 * wave(t, xs)
    yy = np.arange(H, dtype=np.float32)[:, None]
    d = np.abs(yy - (y0 * H + amp[None]))
    d = d / np.sqrt(1 + np.gradient(amp) ** 2)[None]                       # as thick on the slopes as on the crests
    body = np.clip(1.5 - d, 0, 1) + 0.035 * np.exp(-((yy - y0 * H) / 11.0) ** 2)
    ends = np.clip((xs - start) / 160, 0, 1) * np.clip((end - xs) / 60, 0, 1)
    k = (body * ends[None] * o.line * min(1.0, 2.2 * grow[0])).astype(np.float32)
    ys = slice(int(y0 * H) - 40, int(y0 * H) + 41)
    lin = np.clip(img[ys] / 255, 0, 1) ** 2.2
    lin = lin * (1 - 0.75 * np.clip(k[ys], 0, 1)[..., None]) + SIGNAL * np.float32([0.72, 0.55, 0.4]) * k[ys][..., None]
    img[ys] = np.clip(lin, 0, 1) ** (1 / 2.2) * 255
    return img


def pictures(o, only=None):
    P = footage.plan()["shots"]
    mum = {**P[MOTHER], "frames": o.frames}
    mum["hold"] = max(0, o.frames - (P[MOTHER]["frames"] - P[MOTHER]["hold"]))
    T, stops = tone.table(), [float(v) for v in o.light.split(",")]
    still = []
    for q, ev in ((GIRL, stops[1]), (AGENTS, stops[2])):
        rgb, _ = tone.picture(str(ROOT / q["plate"]))
        still.append(printed(tone.apply(np.ascontiguousarray(rgb), T.get("shots", T).get(q["tone"], {})), ev))
    noise = float(footage.film_print()["noise"])
    rs0 = np.random.RandomState(11)
    grain = (rs0.rand(H + 220, W + 380, 3).astype(np.float32) - 0.5) * noise
    end = (o.frames - 1) / FPS
    want = list(range(o.frames)) if only is None else only
    for k, raw in zip(want, footage.pictures(mum, want)):
        t = k / FPS
        first = np.clip(raw.astype(np.float32) / 257 / 255, 0, 1)
        first = (first ** 2.2 * 2.0 ** stops[0]) ** (1 / 2.2) * 255
        ps, a, b = layout(t, o)
        film = np.zeros((H, W, 3), np.float32)
        half, third = (W - o.gap) / 2, (W - 2 * o.gap) / 3
        z = MUM["push"][0] + (MUM["push"][1] - MUM["push"][0]) * footage.ease(k / max(1, o.frames - 1))
        s0, s1, s2 = MUM["at"][0] * W * z - (z - 1) * W * 0.5, half / 2, third / 2      # alone: the whole picture; then her place in the panel
        sx = s0 + (s1 - s0) * a + (s2 - s1) * b
        x0, x1, r = panel(first, *ps[0], z, MUM["at"], sx)
        film[:, x0:x1] += r
        for q, pic, (x, w), begin in ((GIRL, still[0], ps[1], o.second), (AGENTS, still[1], ps[2], o.third)):
            if w > 0.02:
                u = min(1.0, max(0.0, (t - begin) / max(0.1, end - begin)))
                z = q["push"][0] + (q["push"][1] - q["push"][0]) * (0.6 * u + 0.4 * u * u * (3 - 2 * u))
                x0, x1, r = panel(pic, x, w, z, q["at"], x + w / 2)
                rs = np.random.RandomState(1000 + k)
                gy, gx = rs.randint(0, 220), rs.randint(0, 380)
                r += grain[gy:gy + H, gx + x0:gx + x1] * (r.sum(-1, keepdims=True) > 0)
                film[:, x0:x1] += r
        yield (np.clip(line(film, t, o), 0, 255) * 257 + 0.5).astype(np.uint16)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["make", "try"]); ap.add_argument("out")
    ap.add_argument("--frames", type=int, default=190); ap.add_argument("--second", type=float, default=4.40)
    ap.add_argument("--third", type=float, default=5.42); ap.add_argument("--open", type=float, default=0.95)
    ap.add_argument("--gap", type=float, default=12); ap.add_argument("--line", type=float, default=1.0)
    ap.add_argument("--light", default="-0.28,0.12,-0.05"); ap.add_argument("--at", default="0,110,130,189")
    o = ap.parse_args()
    if o.what == "try":
        ks, got = [int(v) for v in o.at.split(",")], []
        for k, x in zip(ks, pictures(o, ks)):
            x = (x >> 8).astype(np.uint8); got.append(cv2.cvtColor(x, cv2.COLOR_RGB2BGR))
            y = x @ np.float32([0.2126, 0.7152, 0.0722])
            print(k, f"{k / FPS:.2f} s", "panels", [f"{a:.0f}+{b:.0f}: {y[:, int(a) + 2:int(a + b) - 2].mean():.0f}" for a, b in layout(k / FPS, o)[0] if b > 8], f"frame {y.mean():.0f}")
        cv2.imwrite(o.out, np.vstack(got), [1, 93]); return
    tmp = Path(o.out).with_name("." + Path(o.out).stem + ".part.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p", "-r", str(FPS), "-c:v", "libx264", "-crf", "12",
                          "-preset", "veryfast", "-aq-mode", "3", "-threads", os.environ.get("NUMBA_NUM_THREADS", "2"), *TAGS, "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
    for x in pictures(o):
        p.stdin.write(x.tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("the encoder failed")
    tmp.replace(o.out)
    print(o.out, footage.probe(o.out))


if __name__ == "__main__":
    main()
