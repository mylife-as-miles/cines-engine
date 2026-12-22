"""relay_void's light balance: what each light layer of a frame is worth in each of its states, the colour of the dark, and how
they become the picture.

There is no geometry here, so a change in this file costs no render: relay_void keeps the layers of every frame it renders
(LAYERS_DIR), and the frame's other states, or a new balance, are developed from the same ones. All lights are built white and
get their colour here. Three kinds of layer:

  gains    ordinary light, through AgX: group -> factor or (r, g, b). A lamp's pool on the floor and its beam in the haze are
           two layers, so each has its own colour
  signal   the signal's own light, laid over the picture in its orange (SIGNAL_RAMP), with its glow
  lit      the signal's light on the pale letters: the same orange, paler where it is strong, and no glow of its own

The edit plays the states of a frame as motion (the light runs along the line, a screen wakes), so what a state adds is all
the viewer sees move. Every state of a frame therefore comes from the same layers through the same steps here and in
shoot.py, and each one adds a whole light: the strip, its glow on the boards, and the edge it gives the object it reaches.

The dark is not black (the author, 22 Dec): `dark` gives it a colour that thickens with distance, read from the mist pass, so
what is near stays crisp and what is far sinks into blue, violet and teal.
"""
import hashlib
import math
import os

import numpy as np

import light_layers as ll

MIST_M = 14.0                               # the mist pass counts the distance up to here (metres)
READ = np.array((0.55, 0.15, 0.30), np.float32)      # how a signal layer's strength is read off its three channels: from the
                                            # red one alone, the blue floor would not carry the glow


def g(colour, gain):
    return tuple(c * gain for c in colour)


# The tints look extreme and have to: AgX washes strong light toward white and keeps a blue or a violet deep only if there is almost
# no green in it (each was found by looking up which light gives the wanted colour after AgX and the film's grade)
FLOOR, BEAM = (0.95, 0.12, 1.95), (2.2, 0.24, 7.6)              # a pool on the blue boards; the haze in the lamp's beam
NIGHT, TEAL = (0.16, 0.55, 2.30), (0.10, 0.80, 2.90)            # the sheen of the far floor; what light is left on the letters
POOL = ((1.25, 0.30, 1.55), (0.45, 0.62, 1.75), (1.35, 0.07, 0.85), (0.95, 0.22, 2.10))     # one tint to each object's pool
RAY = ((1.9, 0.24, 3.6), (0.35, 0.60, 3.4), (2.1, 0.20, 3.0), (1.3, 0.22, 4.6))             # and to the beam over it
GLOW = ((5, 0.35), (20, 0.22), (70, 0.15), (200, 0.08))
DARK = dict(top=(0.070, 0.020, 0.213), low=(0.040, 0.084, 0.257), side=(0.85, 1.0, 1.0), near=(0.018, 0.013, 0.070), reach=2.6, rise=0.8)

MIX = {
    # standby: the trace of light a dark pool keeps. The household phone's pool is kept low and nearly without green: more of
    # it, and the deep red turns to an orange coral beside the signal; the beam over it says that it is lit
    "chain": dict(on=(2.1, 2.9, 2.2, 4.6), ray=(1.3, 1.6, 3.0, 2.4), standby=(0.16, 0.16, 0.25, 0.115), far=g(NIGHT, 4.0),
                  laptop=(0.78, 0.34, 2.70), dial=(0.20, 1.10, 0.95), display=15.0, halo=1.1, strip=(14.0, 16.0, 18.0),
                  spill=(3.2, 8.0, 10.0), edge=(1.4, 0.6, 2.2), glow=GLOW, dark=dict(DARK, reach=5.0, rise=0.9)),
    # each phone's edges in the light its own colour wants: a warm one on the coral, a blue one on the cobalt
    "phones": dict(gains=dict(column=g(FLOOR, 0.9), haze=g(BEAM, 0.50), edge_l=(2.0, 0.60, 0.80), edge_r=(0.75, 0.16, 2.10), face_l=(0.95, 0.27, 0.38),
                              face_r=(0.36, 0.07, 1.00), gleam=g(NIGHT, 1.0)),
                   signal=dict(display=6.5, spill=1.6, veil=0.8, catch=1.2), glow=GLOW, dark=DARK),
    "phone_one": dict(gains=dict(pool=FLOOR, haze=BEAM, rim=(2.0, 0.60, 0.70), gleam=g(NIGHT, 1.3), face=(0.8, 0.8, 1.4)),
                      signal=dict(display=5.5, spill=1.0, veil=0.8), dark_glass=0.6, glow=GLOW, dark=DARK,
                      # the words, by the phone's state: its glow on them, or what light is left in the place
                      word=dict(on=dict(gains=dict(w_rim=(1.6, 0.35, 2.6)), lit=dict(w_foot=3.2, w_glow=2.0, w_face=1.0)),
                                off=dict(gains=dict(w_rim=g(TEAL, 2.0), w_foot=g(TEAL, 0.32), w_face=g(TEAL, 0.23)), lit={}))),
}

# the signal by strength (display space, before the grade): deeper at the top than light_layers' own, and what lies under it gives
# way more, because the violet haze in front of it turned a lit display mustard
SIGNAL_RAMP = ((0.0, (0.0, 0.0, 0.0)), (0.12, (0.135, 0.044, 0.009)), (0.35, (0.430, 0.158, 0.026)), (0.62, (0.790, 0.325, 0.052)),
               (0.82, (0.980, 0.425, 0.075)), (0.93, (1.0, 0.480, 0.100)), (1.0, (1.0, 0.545, 0.145)))
SIGNAL_UNDER = (0.20, 0.62, 0.86)

# the phone's light on a pale surface, by strength (display space, before the grade): deep orange where it is weak, peach where
# it is strong. A white letter in an orange glow is never as saturated as the glow's source
LIT_RAMP = ((0.0, (0.0, 0.0, 0.0)), (0.15, (0.160, 0.055, 0.016)), (0.35, (0.450, 0.175, 0.050)), (0.60, (0.830, 0.400, 0.135)),
            (0.80, (0.985, 0.610, 0.280)), (0.92, (1.0, 0.735, 0.410)), (1.0, (1.0, 0.840, 0.580)))
LIT_UNDER = (0.25, 0.40, 0.65)


# ---------------------------------------------------------------- the states

def seg_lit(mask, k):
    """Segment k (pool k to k+1) is lit when every pool up to and with k+1 is. In 1101 the laptop is lit and the line is not: the
    gap between the headset and the laptop, with the household phone in it, stays dark (the missing link is the question)."""
    return all(c == "1" for c in mask[:k + 2])


def balance(frame, state, word=None):
    """(gains, signal, lit) of a frame's state. `word`: the letters standing in the frame ("on" or "off") or None."""
    m = MIX[frame]
    if frame != "chain":
        gains, signal, lit = dict(m["gains"]), (dict(m["signal"]) if state in ("01", "on") else {}), {}
        if word:
            gains.update(m["word"][word]["gains"])
            lit = dict(m["word"][word]["lit"])
        return gains, signal, lit
    lit_up = [1.0 if c == "1" else m["standby"][i] for i, c in enumerate(state)]
    gains = {f"pool{i}": g(POOL[i], m["on"][i] * lit_up[i]) for i in range(4)}
    gains.update({f"haze{i}": g(RAY[i], m["ray"][i] * lit_up[i]) for i in range(4)})
    gains["far"] = m["far"]
    gains["dial"] = g(m["dial"], lit_up[2])
    gains["laptop"] = m["laptop"] if state[3] == "1" else 0.0
    signal = {}
    if state[0] == "1":
        signal.update(display=m["display"], halo=m["halo"])
    for k in range(3):
        if seg_lit(state, k):
            signal.update({f"{n}{k}": m[n][k] for n in ("strip", "spill", "edge")})
    return gains, signal, {}


# ---------------------------------------------------------------- the dark

def _smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def horizon(cfg, res):
    """The horizon's height in a camera's frame, 0 at the top and 1 at the foot."""
    (x, y, z), (ax, ay, az) = cfg["loc"], cfg["aim"]
    return 0.5 + (az - z) / math.hypot(ax - x, ay - y) * cfg["lens"] / 36.0 * res[0] / res[1]


def air(dark, shape, level, mist=None):
    """The colour of the dark in front of everything the lens sees, scene linear. `low` is what hangs over the far floor, at
    the horizon (`level`), `top` what is over it, `side` how the colour turns toward the frame's left and right, `near` the
    thin veil on what is close. `reach`: the distance (m) at which about two thirds of the far colour is in front of a thing."""
    h, w = shape
    v = ((np.arange(h, dtype=np.float32) + 0.5) / h)[:, None, None]
    u = ((np.arange(w, dtype=np.float32) + 0.5) / w)[None, :, None]
    up = _smooth((level - v) / (dark["rise"] * max(level, 0.35)))
    far = (1.0 - up) * np.array(dark["low"], np.float32) + up * np.array(dark["top"], np.float32)
    turn = _smooth(np.abs(u - 0.5) * 2.0)
    far = far * ((1.0 - turn) + turn * np.array(dark["side"], np.float32))
    if mist is None:                        # no distances: full above the horizon, thinning toward the lens below it
        thick = np.repeat(np.clip(1.0 - (v - level) / (1.0 - level), 0.0, 1.0) ** 2.5, w, axis=1)
    else:
        thick = 1.0 - np.exp(-np.clip(mist[..., :1], 0.0, 1.0) * MIST_M / dark["reach"])
    return (far * thick + (1.0 - thick) * np.array(dark["near"], np.float32)).astype(np.float32)


# ---------------------------------------------------------------- the letters

def region(shape, letters, phone):
    """1 where the letters stand and on the floor before them, fading to 0 round them, 0 on the phone. The boxes are
    (x0, y0, x1, y1) as fractions of the frame."""
    h, w = shape
    v = ((np.arange(h, dtype=np.float32) + 0.5) / h)[:, None]
    u = ((np.arange(w, dtype=np.float32) + 0.5) / w)[None, :]

    def box(b, pad, fade, foot=True):
        m = _smooth((u - b[0] + pad) / fade + 0.5) * _smooth((b[2] + pad - u) / fade + 0.5) * _smooth((v - b[1] + pad * w / h) / (fade * w / h) + 0.5)
        return m * _smooth((b[3] + pad * w / h - v) / (fade * w / h) + 0.5) if foot else m
    return (box(letters, 0.030, 0.030, foot=False) * (1.0 - box(phone, 0.004, 0.004)))[..., None].astype(np.float32)


def stand(plain, word):
    """The plain frame's layers with the word's laid in where the letters are: the rest of the frame is the plain one's,
    number for number, so the edit can wipe from one to the other."""
    m = region(next(iter(plain.values())).shape[:2], word["_letters"], word["_phone"])
    out = {}
    for n, a in word.items():
        if not n.startswith("_"):
            out[n] = plain[n] + m * (a - plain[n]) if n in plain else m * a
    return out


def lay(display, light, ramp, under):
    """Light of one colour over a display-space picture: what lies there gives way by `under`, and the ramp's colour for the
    light's strength (scene linear, after exposure) is screened on."""
    a = 1.0 - np.exp(-np.maximum(light, 0.0))
    xs = [t for t, _ in ramp]
    col = np.stack([np.interp(a, xs, [c[i] for _, c in ramp]) for i in range(3)], axis=2).astype(np.float32)
    return 1.0 - (1.0 - display * (1.0 - a[..., None] * np.array(under, np.float32))) * (1.0 - col)


# ---------------------------------------------------------------- developing

def develop(layers, frame, state, word, path, exposure, level, cold_bloom=((14, 0.05), (60, 0.04))):
    """Write the raw PNG of a frame's state from its layers."""
    m = MIX[frame]
    gains, signal, lit = balance(frame, state, word)
    mist = layers.get("mist")
    if "dark_glass" in m:
        layers = ll.dark_glass(layers, "display", m["dark_glass"])
    shape = next(iter(layers.values())).shape[:2]
    lin = np.zeros((*shape, 3), np.float32)
    for n, k in gains.items():
        if n in layers and np.any(np.asarray(k)):
            lin += layers[n] * np.asarray(k, np.float32)
    lin += air(m["dark"], shape, level, mist)
    lin = lin + ll.bloom(lin, cold_bloom) - lin * sum(w for _, w in cold_bloom)
    d = ll.view(lin, exposure)

    def strength(groups):
        return sum((layers[n] @ READ * k for n, k in groups.items() if n in layers and k), np.zeros(shape, np.float32)) * 2.0 ** exposure
    if signal:
        s = strength(signal)
        s = s * s / (s + m.get("toe", 0.06))        # the last faint reach of it is let go: over the blue it turns a dirty brown
        # the glow is of the light as the eye takes it (a core clipped at 3), so a hot emitter does not flood the frame
        d = lay(d, s + ll.bloom(np.minimum(s, 3.0), m.get("glow", GLOW)), SIGNAL_RAMP, SIGNAL_UNDER)
    if lit:
        d = lay(d, strength(lit), LIT_RAMP, LIT_UNDER)
    ll.write_png(path, d)
    lum = (np.clip(d, 0, 1) * 255.0) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    print(f"RELAY developed {os.path.basename(path)}: {frame} {state}{' with its word' if word else ''}, raw luma mean {lum.mean():.1f}, "
          f"p90 {np.percentile(lum, 90):.0f}, p99 {np.percentile(lum, 99):.0f}", flush=True)
    return d


# ---------------------------------------------------------------- keeping the layers of a render

def source_mark(files):
    h = hashlib.sha1()
    for f in files:
        with open(f, "rb") as s:
            h.update(s.read())
    return h.hexdigest()


def signature(*what):
    """A short mark of everything a frame's layers depend on: the source that builds it and the render's own settings."""
    return hashlib.sha1(repr(what).encode()).hexdigest()[:10]


def half(layers):
    """The layers as they are kept (16 bit), so a state developed at once and one developed from the file are the same."""
    return {n: np.asarray(a, np.float16).astype(np.float32) if np.ndim(a) > 1 else np.asarray(a, np.float32) for n, a in layers.items()}


def keep(path, layers):
    tmp = path + ".part"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(tmp, "wb") as f:
        np.savez_compressed(f, **{n: np.asarray(a, np.float16) if np.ndim(a) > 1 else np.asarray(a, np.float32) for n, a in layers.items()})
    os.replace(tmp, path)


def kept(path):
    with np.load(path) as z:
        return {n: z[n].astype(np.float32) for n in z.files}
