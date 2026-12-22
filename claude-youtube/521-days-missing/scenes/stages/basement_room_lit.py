"""phone_lit (v2-01-10, "...the other phone turned back on."): the finished picture phone_dark, to the pixel, with the
phone's own light laid over it. Nothing is rendered: phone_dark, phone_on and phone_signal are one picture in three lights,
so what the signal state adds to the dark one is the orange on the wool, and the lit display's outline is where the white
display stands. The display itself is laid in the film's signal orange after the view transform (AgX would turn a glowing
orange to peach), with the window's smeared reflection still faintly in the glass.

    python3 scenes/stages/basement_room_lit.py [out.png]      (system Python: numpy, PIL, ffmpeg; from the three finals)

Writes color_phone_lit.png, its graded twin and its corners file (the same corners as phone_dark)."""
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FINALS = os.path.join(HERE, "..", "..", "out", "stages", "basement_room")
SPILL = 1.25                    # how much of the signal state's light on the wool is laid on (1 = the approved signal state)
# the signal's orange by strength, display space (relay_void_mix.SIGNAL_RAMP: deeper than light_layers.AMBER_RAMP)
RAMP = ((0.0, (0.0, 0.0, 0.0)), (0.12, (0.135, 0.044, 0.009)), (0.35, (0.430, 0.158, 0.026)), (0.62, (0.790, 0.325, 0.052)),
        (0.82, (0.980, 0.425, 0.075)), (0.93, (1.0, 0.480, 0.100)), (1.0, (1.0, 0.545, 0.145)))
WEAR = 1.7                      # how plainly the finger marks, the dust and the hairline show in the lit glass
UNDER = (0.10, 0.44, 0.72)       # how much of the room's light on the wool gives way where the orange is strongest (r, g, b)
GLOW = ((3.0, 0.16), (11.0, 0.13), (38.0, 0.085), (120.0, 0.05))      # the air and the lens round the lit glass: sigma in 1080p pixels, weight


def orange(a):
    x = [p for p, _ in RAMP]
    return np.stack([np.interp(a, x, [c[i] for _, c in RAMP]) for i in range(3)], -1)


def blur(a, sigma):
    """Gaussian blur, separable, edges held."""
    r = max(1, int(round(3 * sigma)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    for ax in (0, 1):
        n = a.shape[ax] + 2 * r
        p = np.pad(a, [(r, r) if i == ax else (0, 0) for i in range(2)], mode="edge")
        size = n + len(k) - 1
        shape = [1, 1]
        shape[ax] = -1
        f = np.fft.irfft(np.fft.rfft(p, size, axis=ax) * np.fft.rfft(k, size).reshape(shape), size, axis=ax)
        a = np.take(f, range(2 * r, 2 * r + a.shape[ax]), axis=ax)
    return a


def marks(u, v):
    """What fingers left on the glass, as a factor on its light: two long swipes, a thumb's worth of haze, dust, a hairline.
    u, v: -1..1 across and down the display."""
    rng = np.random.default_rng(12)
    x, y = u * 0.0345, v * 0.0745                                     # metres on the glass
    f = np.ones_like(u)
    for (x0, y0), turn, long, wide, bend, deep in (((-0.004, 0.012), 72.0, 0.052, 0.0065, 5.0, -0.075), ((0.014, -0.020), 64.0, 0.040, 0.0055, -6.0, -0.060),
                                                   ((-0.016, -0.034), 28.0, 0.018, 0.0060, 8.0, 0.040)):
        t = np.radians(turn)
        a, b = (x - x0) * np.cos(t) + (y - y0) * np.sin(t), -(x - x0) * np.sin(t) + (y - y0) * np.cos(t)
        b = b - bend * a * a
        streak = sum(w * np.sin(b * k + p) for k, w, p in zip((1500.0, 2600.0, 4100.0, 900.0), (0.30, 0.25, 0.15, 0.30), rng.uniform(0, 6.28, 4)))
        f += deep * np.exp(-(a / long * 2) ** 4 - (b / wide) ** 2) * (0.75 + 0.55 * streak)
    for x0, y0, r, deep in ((0.017, 0.048, 0.0085, -0.045), (-0.013, 0.040, 0.0075, -0.030)):         # two finger tips (their ridges are finer than a pixel)
        d = np.hypot((x - x0) / 0.8, y - y0)
        f += deep * np.exp(-(d / r) ** 4) * (0.8 + 0.2 * np.sin(x * 1500.0 + y * 900.0))
    for x0, y0, r, deep in zip(rng.uniform(-0.034, 0.034, 46), rng.uniform(-0.074, 0.074, 46), rng.uniform(0.00012, 0.00034, 46), rng.uniform(0.10, 0.32, 46)):
        f -= deep * np.exp(-(((x - x0) ** 2 + (y - y0) ** 2) / r ** 2))
    a, b = (x + 0.006) * 0.93 + (y - 0.058) * -0.36, (x + 0.006) * 0.36 + (y - 0.058) * 0.93
    f += 0.10 * np.exp(-(b / 0.00016) ** 2) * (np.abs(a) < 0.011) * (0.5 + 0.5 * np.cos(a / 0.011 * np.pi))
    return f


def grade_filter():
    """The film's grade, read from shoot.py, so that this picture always gets the same one as its dark twin."""
    s = open(os.path.join(HERE, "..", "shoot.py")).read()
    return "".join(re.findall(r'"([^"]*)"', re.search(r"^GRADE = \((.*?)\)\n", s, re.S | re.M).group(1)))


def main(out):
    from PIL import Image
    read = lambda n: np.asarray(Image.open(os.path.join(FINALS, f"color_phone_{n}.png")).convert("RGB")).astype(np.float64) / 255.0
    dark, sig = read("dark"), read("signal")
    h, w, _ = dark.shape
    meta = json.load(open(os.path.join(FINALS, "color_phone_dark.corners.json")))
    c = np.array(list(meta["corners"].values()))
    # the display's outline: there and nowhere else the signal state adds blue
    yy, xx = np.mgrid[0:h, 0:w]
    near = (xx > c[:, 0].min() - 5) & (xx < c[:, 0].max() + 5) & (yy > c[:, 1].min() - 5) & (yy < c[:, 1].max() + 5)
    white = np.median(sig[..., 2][int(c[:, 1].mean()) - 40:int(c[:, 1].mean()) + 40, int(c[:, 0].mean()) - 40:int(c[:, 0].mean()) + 40])
    m = np.clip((sig[..., 2] - dark[..., 2]) / np.maximum(white - dark[..., 2], 0.2), 0.0, 1.0) * near
    m = np.where(m > 0.93, 1.0, m)
    edge = blur(m, 1.6) > 0.01                                    # the display with the few pixels its brightness reaches into
    # the light on the wool: the two states' difference, in linear light. Where the orange is strong the room's own pale light
    # gives way under it (blue most), as it does when a camera exposes for the glow: the wool turns orange, never peach
    lin, lin_s = dark ** 2.2, sig ** 2.2
    add = np.maximum(lin_s - lin, 0.0) * ~edge[..., None]
    halo = sum(wt * blur(m, s * h / 1080.0) for s, wt in GLOW)
    here = np.clip(blur(add[..., 0], 5.0) * 2.6 + halo * 1.1, 0.0, 1.0)[..., None]
    pic = np.clip(lin * (1.0 - here * np.array(UNDER)) + SPILL * add * np.array((1.0, 0.80, 0.55)), 0.0, 1.0) ** (1 / 2.2)
    pic = 1.0 - (1.0 - pic) * (1.0 - orange(np.clip(halo, 0, 1)) * (0.75, 0.62, 0.5))
    # the lit glass: deep orange, strongest a little above its middle and falling off toward the rim; the window's smeared
    # reflection, finger marks, dust and one hairline show in it because the light is behind them
    refl = blur(dark @ np.array([0.2126, 0.7152, 0.0722]), 1.2)
    refl = np.clip((refl - 0.06) / 0.50, 0.0, 1.0)
    u = (xx - c[:, 0].mean()) / (np.ptp(c[:, 0]) / 2)
    v = (yy - c[:, 1].mean()) / (np.ptp(c[:, 1]) / 2)
    fall = np.clip(((u + 0.16) * 0.78) ** 2 + ((v + 0.22) * 0.80) ** 2, 0, 1.7)
    level = 0.800 - 0.230 * fall + 0.075 * refl - 0.050 * np.clip(np.maximum(np.abs(u), np.abs(v)), 0, 1) ** 8
    level = level * (1.0 + WEAR * (marks(u, v) - 1.0))
    glass = orange(level) + 0.045 * refl[..., None] * np.array([0.0, 0.50, 0.55])
    pic = pic * (1.0 - m[..., None]) + glass * m[..., None]
    grain = (np.random.default_rng(7).random((h, w, 1)) - 0.5) * (np.abs(pic - dark).max(-1, keepdims=True) > 0.5 / 255)
    img = np.clip(np.round(pic * 255.0 + grain), 0, 255).astype(np.uint8)
    Image.fromarray(img).save(out)
    root = out[:-4]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out, "-vf", grade_filter(), root + "_graded.png"], check=True)
    meta.update(camera="phone_lit", state="lit")
    json.dump(meta, open(root + ".corners.json", "w"), indent=2)
    d = np.abs(img.astype(int) - np.round(dark * 255).astype(int)).max(-1)
    g = np.asarray(Image.open(root + "_graded.png").convert("RGB")).astype(float)
    lum = g @ np.array([0.2126, 0.7152, 0.0722])
    inside = m >= 1
    print(f"phone_lit: display {inside.sum()} px, graded colour {np.median(g[inside], 0).round()} (10-90 % red {np.percentile(g[inside][:, 0], (10, 90))}, "
          f"green {np.percentile(g[inside][:, 1], (10, 90))}, blue {np.percentile(g[inside][:, 2], (10, 90))}); {100 * (d == 0).mean():.0f} % of the frame identical to phone_dark, "
          f"luma mean {lum.mean():.1f}, p90 {np.percentile(lum, 90):.0f}, p99 {np.percentile(lum, 99):.0f}")


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(FINALS, "color_phone_lit.png"))
