#!/usr/bin/env python3
"""The sounds of the moving graphics: glazed tiles, heavy paper, pencil, thread, a stone under water.

    <python with numpy, scipy> audio/tools/foley.py [shot id ...]      audio/foley_v2.json -> audio/sfx/gfx/<shot id>.flac
    <python with numpy, scipy> audio/tools/foley.py palette OUT.wav    every sound once, a second apart, to listen to
    <python with numpy, scipy> audio/tools/foley.py hull               the freighter's room tone -> audio/sfx/amb_hull.flac
    <python with numpy, scipy> audio/tools/foley.py leaves             a light wind in one tree -> audio/sfx/amb_tree_wind.flac
    <earshot's python>         audio/tools/foley.py takes              the real ones (paper, pencil, water, a cup set down)

Tile, tap, thread, pencil and stone are made here. "take" sounds are earshot's (github.com/Leonxlnx/earshot, MIT): learned from
public-domain recordings and rendered in code, so the same name and number is the same sound on any machine.

One stereo track per moving graphic, as long as the graphic, laid at its first frame by audio/tools/mix.py. The rules are
the ones the good motion films keep (Cinetic, sound-design.md): few, close, dry and quiet; the attack sits on the frame where
the thing is SEEN to happen; a sound is what the thing on screen is made of; it is gone in a fifth of a second; nothing rings,
nothing sweeps, no bells, no trailer hits. The real game, the call and the phone's screen stay silent; the film's own freighter
(scenes/stages/lantern.py) has a low hull tone (`hull`, a bed) and dry lamps (`lamp`, `out`).

audio/foley_v2.json: {"shots": {id: [[seconds in the shot, sound, {options}], ...]}}. Options: "db" peak before the master
(the voice peaks near -4), "x" place on screen 0..1, "size" and "soft" of a tile or a tap, "len" of a line, a rotor or a take,
"to"/"rate"/"rate_to" for a patter of tiles, "take" one of earshot's sounds with its number ("paper/page 2") and "from" where
it starts, "hit" the second in the take that lands on the frame, "lp" darkens anything.
"""
import json, os, subprocess, sys

import numpy as np
from scipy import signal as sg

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLAN, OUT, TAKES = (os.path.join(ROOT, p) for p in ("audio/foley_v2.json", "audio/sfx/gfx", "out/audio/foley_takes"))
db = lambda g: 10 ** (g / 20)


def band(x, lo=None, hi=None, order=2):
    if lo and hi: s = sg.butter(order, [lo, hi], "bandpass", fs=SR, output="sos")
    elif lo: s = sg.butter(order, lo, "highpass", fs=SR, output="sos")
    else: s = sg.butter(order, hi, "lowpass", fs=SR, output="sos")
    return sg.sosfilt(s, x)


def ring(n, parts, r):
    """Short partials: (Hz, seconds to 1/e, level)."""
    t = np.arange(n) / SR
    return sum(a * np.exp(-t / d) * np.sin(2 * np.pi * f * t + r.uniform(0, .6)) for f, d, a in parts)


def burst(n, lo, hi, d, r): return band(r.standard_normal(n), lo, hi) * np.exp(-np.arange(n) / SR / d)


def norm(x): return x / (np.abs(x).max() or 1)


def tile(r, size=1.0, soft=.35, bounce=True):
    """A glazed tile set down on a bed of mortar: contact, three or four partials that die at once, the body under it."""
    n = int(.22 * SR); f = 1240 / size * (1 + r.normal(0, .045)); k = 1 - .75 * soft
    parts = [(f * q * (1 + r.normal(0, .012)), d * (1.1 - .4 * soft), a) for q, d, a in ((1, .021, 1), (1.79, .015, .62 * k), (2.63, .011, .42 * k), (3.71, .008, .22 * k), (5.2, .005, .12 * k))]
    x = ring(n, parts, r) + .62 * ring(n, [(172 / size ** .5 * (1 + r.normal(0, .06)), .026, 1), (318 / size ** .5, .017, .5)], r) + 1.1 * k * norm(burst(n, 1900, 8200, .0032, r)) + .35 * norm(burst(n, 250, 900, .012, r))
    if bounce and r.random() < .6:                                       # the other edge comes down a moment later
        i = int(r.uniform(.017, .031) * SR); x[i:] += db(r.uniform(-15, -9)) * x[:-i]
    return norm(x), 0


def tap(r, size=1.0, soft=.6):
    """A felt-soft tap: something of weight comes to rest. Enough at 200-300 Hz to be there on a phone."""
    n = int(.34 * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum((62 + 40 * np.exp(-t / .018)) / size) / SR
    x = np.sin(ph) * np.exp(-t / .046) + .55 * ring(n, [(214 / size, .034, 1), (331 / size, .022, .6)], r) + .30 * norm(burst(n, 180, 900 - 500 * soft, .020, r)) + .10 * (1 - soft) * norm(burst(n, 1500, 5000, .003, r))
    return norm(x), 0


def thread(r, size=1.0, soft=.5):
    """A taut thread let go: a snip, then a damped pluck that has no time to become a note."""
    n = int(.20 * SR); p = int(SR / (205 / size * (1 + r.normal(0, .05)))); b = band(r.standard_normal(p), 200, 3800 - 2200 * soft); y = np.zeros(n); y[:p] = b - b.mean()
    for i in range(p, n): y[i] = .5 * .955 * (y[i - p] + y[i - p + 1])
    return norm(norm(y) * np.exp(-np.arange(n) / SR / .042) + .45 * norm(burst(n, 2600, 9000, .0022, r))), 0


def pencil(r, size=1.0, soft=.4, length=.4):
    """One line of soft pencil on thick paper: the tooth of the paper under the speed of the hand."""
    n = int(length * SR); u = np.linspace(0, 1, n); v = np.sin(np.pi * u ** .62) ** .8                           # quick in, slow out
    tooth = band(r.standard_normal(n + SR // 10), 24, 95)[SR // 10:]; tooth = 1 + .75 * norm(tooth)
    x = (norm(band(r.standard_normal(n), 1100, 4300 - 1500 * soft)) + .35 * norm(band(r.standard_normal(n), 320, 900))) * np.maximum(tooth, .05) * v
    return norm(x), 0


def stone(r, size=1.0, soft=.5):
    """Glass touches a stone at the bottom of a river, heard from inside the water: dull, and once more as it settles."""
    n = int(.42 * SR); x = ring(n, [(388 / size, .038, 1), (641 / size, .026, .7), (1010 / size, .016, .4), (118, .050, .8)], r) + .3 * norm(burst(n, 300, 1100, .012, r)); y = band(x, None, 1050)
    i = int(.185 * SR); y[i:] += .36 * band(x, None, 700)[:-i]
    return norm(y), 0


def rotor(r, size=1.0, soft=.5, length=5.0):
    """A small drone in the open air, flying off: four propellers that never quite agree, less and less of the top with the distance."""
    n = int(length * SR); t = np.arange(n) / SR; x = np.zeros(n); u = t / length; slow = lambda hz: norm(np.interp(t, np.arange(0, length + 2, 1 / hz), r.standard_normal(len(np.arange(0, length + 2, 1 / hz)))))
    for f in (171, 176.5, 183, 188):
        ph = 2 * np.pi * np.cumsum(f / size * (1 + .010 * slow(1.6) + .004 * slow(5) - .012 * u)) / SR + r.uniform(0, 6.28)          # blades past the ear, their speed trimmed all the time
        x += sum(np.sin(k * ph + r.uniform(0, 6.28)) * a for k, a in ((1, 1), (2, .72), (3, .46), (4, .30), (5, .20), (6, .15), (8, .09))) * (1 + .22 * slow(3))
        x += .55 * norm(band(r.standard_normal(n), 900, 5200)) * (.45 + .55 * (.5 + .5 * np.sin(ph)) ** 3)                           # the air they chop
    near, far = band(x, 120, 5200 - 2600 * soft), band(x, 140, 1500); x = near * (1 - u) + 1.25 * far * u
    e = np.minimum(1, t / .12) * np.minimum(1, (length - t) / .35); return norm(x * e) * db(-7 * u), 0


def relay(r, size=1.0, soft=.5):
    """A small switch: two contacts that meet, four milliseconds apart, and the little box they sit in."""
    n = int(.12 * SR); x = norm(burst(n, 1300, 6200 - 3000 * soft, .0016, r)); i = int(r.uniform(.0035, .0050) * SR); x[i:] += .7 * x[:-i].copy()
    return norm(x + .5 * ring(n, [(420 / size, .012, 1), (760 / size, .007, .6), (190 / size, .018, .5)], r)), 0


def lamp(r, size=1.0, soft=.5, length=.6):
    """A ship's lamp burns up: the filament's own hum swells behind thick glass and sinks again; a dry contact at its start."""
    n = int((length + .35) * SR); t = np.arange(n) / SR; e = np.minimum(1, t / .07) * np.where(t < length, 1, np.exp(-(t - length) / .09)) * (.82 + .18 * np.sin(2 * np.pi * 7.3 * t + r.uniform(0, 6)))
    x = sum(a * np.sin(2 * np.pi * f / size * t + r.uniform(0, 6.28)) for f, a in ((100, .5), (200, 1), (300, .42), (400, .5), (600, .22), (800, .12))) * e + .25 * norm(band(r.standard_normal(n), 300, 1400)) * e
    y, _ = relay(r, size, .9); x = norm(x); x[: len(y)] += .55 * y
    return norm(x), 0


def out(r, size=1.0, soft=.5):
    """The lamp goes out: the hum breaks off, the wire ticks once in the cooling glass."""
    n = int(.62 * SR); t = np.arange(n) / SR; x = sum(a * np.sin(2 * np.pi * f / size * t) for f, a in ((100, .5), (200, 1), (400, .4))) * np.exp(-t / .035)
    y, _ = relay(r, size, .6); x = .5 * norm(x); x[: len(y)] += y; i = int(.34 * SR); k = ring(n - i, [(2350, .012, 1), (3720, .007, .5)], r); x[i:] += .10 * norm(k)
    return norm(x), 0


def hull(seconds=24.0, seed=521):
    """Room tone of the freighter: the engines far down in the steel, slow air in a duct. Made to loop."""
    r = np.random.default_rng(seed); f = int(3 * SR); n = int(seconds * SR) + f; t = np.arange(n) / SR; ch = []
    slow = lambda hz: np.interp(t, np.arange(0, t[-1] + 2 / hz, 1 / hz), r.standard_normal(len(np.arange(0, t[-1] + 2 / hz, 1 / hz))))
    core = sum(a * np.sin(2 * np.pi * h * t + .8 * slow(.4) + r.uniform(0, 6)) * (1 + .25 * slow(.5)) for h, a in ((47, 1), (94, .55), (141, .30), (188, .16)))
    for _ in range(2):
        w = r.standard_normal(n); x = .8 * norm(core) + 1.0 * norm(band(w, 45, 210)) + .16 * norm(band(w, 350, 1500)) * (1 + .3 * slow(.3)); a = np.linspace(0, 1, f)
        x[:f] = x[:f] * np.sqrt(a) + x[-f:] * np.sqrt(1 - a); ch.append(x[:-f])
    return norm(np.stack(ch, 1)) * .5


def leaves(seconds=22.0, seed=760):
    """A light wind in the leaves of one tree, by day: soft air below, many small dry leaves above it, their number and their
    level going up and down with the wind. Made to loop."""
    r = np.random.default_rng(seed); f = int(3 * SR); n = int(seconds * SR) + f; t = np.arange(n) / SR; ch = []
    slow = lambda hz: np.interp(t, np.arange(0, t[-1] + 2 / hz, 1 / hz), r.standard_normal(len(np.arange(0, t[-1] + 2 / hz, 1 / hz))))
    wind = np.clip(.5 + .22 * band(slow(.35), hi=.6) / .55 + .10 * slow(1.1), .15, 1)                  # one wind for both sides
    fall = np.exp(-np.arange(int(.03 * SR)) / SR / .0045)
    for _ in range(2):
        w = r.standard_normal(n); hits = (r.random(n) < (60 + 420 * wind ** 2) / SR) * r.lognormal(0, .7, n)       # each a leaf that touches another
        grain = band(w * sg.fftconvolve(hits, fall)[:n], 1500, 6200); hush = band(r.standard_normal(n), 700, 4200) * (.35 + .65 * wind) * (1 + .18 * slow(6))
        x = 1.0 * grain / grain.std() * (.5 + .5 * wind) + 1.1 * hush / hush.std() * .8 + .55 * norm(band(w, 120, 520)) * 3 * (.6 + .4 * wind); a = np.linspace(0, 1, f)
        x[:f] = x[:f] * np.sqrt(a) + x[-f:] * np.sqrt(1 - a); ch.append(x[:-f])
    return norm(np.stack(ch, 1)) * .5


def take(name, start=0.0, length=None):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(TAKES, name.replace("/", "_").replace(" ", "_") + ".wav"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)[int(start * SR):]
    x = x[: int(length * SR)] if length else x
    a, b = min(len(x) // 4, int(.006 * SR)), min(len(x) // 3, int(.09 * SR)); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= (.5 + .5 * np.cos(np.linspace(0, np.pi, b)))[:, None]
    return x / np.abs(x).max()


MADE = dict(tile=tile, tap=tap, thread=thread, pencil=pencil, stone=stone, rotor=rotor, relay=relay, lamp=lamp, out=out)


def place(buf, x, t, x_on, g):
    """At the attack, equal power left to right, never further out than a third of the way: the graphic is in front of us."""
    a = np.pi / 4 * (1 + .66 * (2 * x_on - 1)); x = (x[:, None] if x.ndim == 1 else x) * np.array([np.cos(a), np.sin(a)]) * 2 ** .5
    i = int(round(t * SR)); x = x[-i:] if i < 0 else x; i = max(0, i); j = min(len(buf), i + len(x)); buf[i:j] += g * x[: j - i]


def track(shot, events, dur):
    buf = np.zeros((int((dur + .35) * SR), 2))                           # it may ring a little past the cut
    for k, (t, kind, o) in enumerate(events):
        r = np.random.default_rng([521, k, *shot.encode()]); g, x_on = db(o.get("db", -26)), o.get("x", .5)
        dark = lambda y: y if "lp" not in o else norm(sg.sosfiltfilt(sg.butter(2, o["lp"], "lowpass", fs=SR, output="sos"), y, axis=0))
        if kind == "patter":                                             # a rush of tiles: uneven, each its own size and distance
            q, t1, r0, r1 = t, o["to"], o["rate"], o.get("rate_to", o["rate"])
            while q < t1:
                u = (q - t) / (t1 - t); far = r.beta(2, 1.4); y, _ = tile(r, o.get("size", 1) * r.uniform(.86, 1.2), min(1, .35 + .6 * far)); y = band(y, None, 7000 - 5200 * far)
                place(buf, norm(y), q, np.clip(x_on + (o.get("x_to", x_on) - x_on) * u + r.normal(0, .16), 0, 1), g * db(-13 * far + r.normal(0, 1.5) + o.get("swell", 0) * (u - 1)))
                q += r.gamma(6, 1 / 6) / (r0 + (r1 - r0) * u)
        elif "/" in kind: place(buf, dark(take(kind, o.get("from", 0), o.get("len"))), t - (o.get("hit", 0) - o.get("from", 0)), x_on, g)
        else:
            y, hit = MADE[kind](r, o.get("size", 1.0), o.get("soft", .5), **({"length": o["len"]} if kind in ("pencil", "rotor", "lamp") else {})); place(buf, dark(y), t - hit / SR, x_on, g)
    return buf


def write(path, x, codec=("-c:a", "flac", "-sample_fmt", "s32", "-bits_per_raw_sample", "24")):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", *codec, path], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["takes"]:
        from earshot import make
        want = {}
        for ev in json.load(open(PLAN))["shots"].values():
            for _, kind, _ in ev:
                if "/" in kind: n, k = kind.split(); want[n] = max(want.get(n, 1), int(k))
        os.makedirs(TAKES, exist_ok=True)
        for n, k in want.items(): make.make(sound=n, out=os.path.join(TAKES, n.replace("/", "_") + ".wav"), n=max(2, k), sr=SR, bits=24); print(n, k)
    elif sys.argv[1:2] == ["hull"]:
        write(os.path.join(ROOT, "audio/sfx/amb_hull.flac"), hull()); print("audio/sfx/amb_hull.flac")
    elif sys.argv[1:2] == ["leaves"]:
        write(os.path.join(ROOT, "audio/sfx/amb_tree_wind.flac"), leaves()); print("audio/sfx/amb_tree_wind.flac")
    elif sys.argv[1:2] == ["palette"]:
        r = np.random.default_rng(7); L = [("tile", tile(r)[0]), ("tile soft", tile(r, 1.2, .8)[0]), ("tap", tap(r)[0]), ("tap hard", tap(r, .8, .2)[0]), ("thread", thread(r)[0]), ("pencil", pencil(r, length=.5)[0]), ("relay", relay(r)[0]), ("lamp", lamp(r, length=.5)[0]), ("out", out(r)[0]), ("stone", stone(r)[0])]
        buf = np.zeros((SR * (len(L) + 1), 2))
        for i, (n, x) in enumerate(L):
            place(buf, x, .2 + i, .5, db(-6)); w = SR // 200; e = np.sqrt((x[: len(x) // w * w].reshape(-1, w) ** 2).mean(1)); k = (np.where(e > db(-30) * e.max())[0][-1] + 1) * w / SR; F = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR)
            print(f"{.2 + i:4.1f} s  {n:10} gone after {1000 * k:4.0f} ms, centre {(F * f).sum() / F.sum():5.0f} Hz")
        write(sys.argv[2], buf, ("-c:a", "pcm_s24le"))
    else:
        plan = json.load(open(PLAN)); edl = {s["id"]: s for s in json.load(open(os.path.join(ROOT, "design/edit/EDL_v2.json")))["shots"]}
        for shot, ev in plan["shots"].items():
            if sys.argv[1:] and shot not in sys.argv[1:]: continue
            x = track(shot, ev, edl[shot]["duration"] + float(edl[shot].get("source", {}).get("in") or 0)); write(os.path.join(OUT, shot + ".flac"), x); print(f"{shot} {len(ev)} sounds, {edl[shot]['duration']:.2f} s, peak {20 * np.log10(np.abs(x).max() + 1e-9):.1f} dB")
