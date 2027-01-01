"""Does everything truly stand on something? Numbers only, no picture.

    contact(place)       after build() (and dress()): lists every small thing that hangs over what it should stand on, or has gone into it, in millimetres
Two things touch when they are less than TOUCH apart. What touches is one heap; a heap that touches nothing large floats. Things held by one parent are
one thing (a mug and its handle) and may go into each other; a screw in a wall or a stalk in earth is counted apart, because its way in is not from above."""
import importlib
import os

import bpy
import numpy as np
from mathutils import Vector

from clutter_lay import solid, tree, triangles

SMALL, TOUCH, SINK, LOOK = 0.45, 0.00025, 0.0003, 0.030                             # metres: what counts as small; touching; gone in; how deep and far is looked
WORDS = ("her_kitchen", "romania_table", "suitcase_hall", "friend_room")           # places whose o["only"] is a list of states, not a thing's own name
OUT = os.environ.get("CONTACT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out", "detail", "contact.txt")


def top(o):
    while o.parent is not None:
        o = o.parent
    return o.name


class Thing:
    def __init__(self, o, V, T):
        self.o, self.name, self.V, self.T = o, o.name, V, T
        self.lo, self.hi = V.min(0), V.max(0)
        self.small = (self.hi - self.lo).max() < SMALL
        self.root = top(o) if o.parent is not None else None
        self.only = o.get("only") or ""
        self._t = None

    @property
    def t(self):
        if self._t is None:
            self._t = tree(self.V, self.T)
        return self._t


def near(a, b):
    """Smallest distance between two things (capped at 3 mm), from the corner points of each to the faces of the other."""
    best = 0.003
    for p, q in ((a, b), (b, a)):
        on = ((p.V > q.lo - best) & (p.V < q.hi + best)).all(1)
        W = p.V[on]
        if len(W) > 1500:
            W = W[np.argsort(W[:, 2])[:: max(1, len(W) // 1500)]]
        for v in W.tolist():
            d = q.t.find_nearest(v, best)[3]
            if d is not None and d < best:
                best = d
                if d < 1e-5:
                    return d
    return best


def depth(a, b):
    """How far a has gone into b, and how upright b's face is there (1 = a has sunk down into it)."""
    inn, out, nz = 0.0, 0.0, 0.0
    on = ((a.V > b.lo - LOOK) & (a.V < b.hi + LOOK)).all(1)
    W = a.V[on]
    W = W[:: len(W) // 2500 + 1]
    for v in W.tolist():
        p, n, _, d = b.t.find_nearest(v, LOOK)
        if p is None:
            continue
        if (Vector(v) - p).dot(n) < 0:
            if d > inn:
                inn, nz = d, n.z
        else:
            out = max(out, d)
    return (min(inn, out) if out else inn), abs(nz)


def drop(h, things):
    """From a heap straight down: the nearest thing not of it, and how far."""
    best, who = 9.0, None
    for a in h:
        W = a.V[np.argsort(a.V[:, 2])[:400:4]] if len(a.V) > 400 else a.V
        for b in things:
            if b in h or (b.hi[:2] < a.lo[:2]).any() or (b.lo[:2] > a.hi[:2]).any() or b.lo[2] > a.hi[2]:
                continue
            for v in W.tolist():
                p, _, _, d = b.t.ray_cast(v, (0, 0, -1), best)
                if p is not None and d < best:
                    best, who = d, b.name
    return best, who


def contact(place, write=True, skip=("smoke", "steam", "haze", "air", "mist", "glow", "flame", "snow", "fog")):
    dg = bpy.context.evaluated_depsgraph_get()
    things = []
    for o in bpy.context.scene.objects:
        if solid(o) and not o.name.lower().startswith(skip) and max(o.dimensions) > 0.0012:
            g = triangles(o, dg)
            if g:
                things.append(Thing(o, *g))
    lo, hi = np.array([q.lo for q in things]), np.array([q.hi for q in things])
    touch, sunk, inside = [], [], 0
    for i, a in enumerate(things):
        if not a.small:
            continue
        for j in np.nonzero(((lo < a.hi + 0.003) & (hi > a.lo - 0.003)).all(1))[0]:
            b = things[j]
            if j == i or (b.small and j < i):
                continue
            one = a.root is not None and a.root == b.root
            hit = bool(a.t.overlap(b.t))
            if hit or one and near(a, b) < 0.0006 or near(a, b) < TOUCH:
                touch.append((i, int(j)))
            if hit and not one:
                d, nz = depth(a, b) if a.lo[2] >= b.lo[2] or not b.small else depth(b, a)
                if d > SINK:
                    if nz > 0.6:
                        sunk.append((d, a, b))
                    else:
                        inside += 1
    states = [None]
    if place in WORDS:
        import romania_table_kit as k
        states = sorted({c.get("state", "") for c in importlib.import_module(place).CAMERAS.values()})
    lines = {}
    for s in states:
        here = {i for i, q in enumerate(things) if s is None or not q.only or k.shown(q.only, s)}
        up = list(range(len(things)))

        def find(i):
            while up[i] != i:
                up[i] = up[up[i]]
                i = up[i]
            return i
        for i, j in touch:
            if i in here and j in here and things[j].small:
                up[find(i)] = find(j)
        held = {find(i) for i, j in touch if i in here and j in here and not things[j].small}
        heaps = {}
        for i in here:
            if things[i].small and find(i) not in held:
                heaps.setdefault(find(i), []).append(things[i])
        for h in heaps.values():
            d, who = drop(h, [things[i] for i in here])
            low = min(h, key=lambda q: q.lo[2])
            c = (low.lo + low.hi) / 2
            names = ", ".join(sorted({q.name.split(".")[0] for q in h})[:4])
            w = f"{d * 1000:7.2f} mm over {who}" if who else "nothing under it"
            lines.setdefault(f"{'FLOATS' if d < 0.03 else 'HANGS '} {w:34s} {names}  at ({c[0]:.3f}, {c[1]:.3f}, {low.lo[2]:.3f})", []).append(s)
    seen = {}
    for d, a, b in sunk:
        if place in WORDS and a.only and b.only and not set(a.only.split()) & set(b.only.split()):
            continue
        key = (a.name.split(".")[0], b.name.split(".")[0])
        if key not in seen or d > seen[key][0]:
            seen[key] = (d, a, b, seen.get(key, (0, 0, 0, 0))[3] + 1)
    out = [f"== {place}: {sum(q.small for q in things)} small things of {len(things)}; {len(lines)} float, {len(seen)} kinds have sunk in, {inside} go in from the side (screws, stalks, folds: not counted)"]
    out += [f"  {n}" + (f"  [{'; '.join(s)}]" if s[0] is not None and len(s) < len(states) else "") for n, s in sorted(lines.items())]
    out += [f"  SUNK   {d * 1000:7.2f} mm into {b.name:24s} {a.name}" + (f" ({n} of them)" if n > 1 else "") for d, a, b, n in sorted(seen.values(), key=lambda q: -q[0])]
    text = "\n".join(out)
    print(text, flush=True)
    if write:
        old = open(OUT).read().split("\n== ") if os.path.exists(OUT) else []
        keep = [("" if q.startswith("== ") else "== ") + q.strip() for q in old if q.strip() and not q.lstrip("= ").startswith(place + ":")]
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "w") as f:
            f.write("\n\n".join(keep + [text]) + "\n")
    return out
