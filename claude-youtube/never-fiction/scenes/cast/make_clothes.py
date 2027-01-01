"""Cut, sew and drape one character's clothes for one pose. Runs in the editor's solver environment (no Blender):

    BE=/home/user/cast/be-home/Runtimes/cloth-bake
    PYTHONPATH=$BE/source:$BE/metal/src $BE/venv/bin/python -B make_clothes.py <character> <pose|a> [garment ...]

Needs cloth_body.py's exports. Each garment is sewn on the A-pose body, settles there, rides the body into the film
pose, and settles again on its seat and table. Writes $CAST_OUT/cloth/<character>-<pose>-<garment>.npz, which dress.py
finishes in Blender. Pose "a" stops after the first settling.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import drape as D  # noqa: E402
from patterns.wardrobe import garment, WEARS  # noqa: E402
from patterns.wearer import OUT, Wearer  # noqa: E402

with open(os.path.join(HERE, "cast_spec.json")) as fh:
    SPEC = json.load(fh)["characters"]


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def props_at(props, u, floor=False):
    """Boxes of the seat, table and floor at a fraction of the way into the pose. Once the legs are lifted and still
    the seat slides in from behind, a hand's breadth low, over the calves and under the thighs, then comes up and
    forward into place; the table slides in under the forearms and rises the last few centimetres. The floor only
    matters to somebody sitting on it."""
    V, F, n = [], [], 0
    for name, (lo, hi) in props.items():
        if "_leg" in name:
            continue
        lo, hi = np.array(lo, float), np.array(hi, float)
        off = np.zeros(3)
        if "table" in name or "desk" in name:
            off = np.array([0, -0.60 * (1 - ease((u - 0.60) / 0.20)), -0.06 * (1 - ease((u - 0.80) / 0.20))])
        elif "seat" in name or "stool" in name or "chair" in name:
            hi[2] -= 0.006                                   # the cushion gives; cloth lies between
            lo[2] = max(lo[2], hi[2] - 0.06)
            a, b = 1 - ease((u - 0.70) / 0.14), 1 - ease((u - 0.84) / 0.16)
            off = np.array([0, 0.60 * a + 0.06 * b, -0.09 * b])
        elif "floor" in name:
            if not floor:
                continue
            hi[2] -= 0.006
            off = np.array([0, 0, -1.0 * (1 - ease((u - 0.70) / 0.05)) - 0.20 * (1 - ease((u - 0.74) / 0.26))])
        v, f = D.box(lo + off, hi + off)
        V.append(v)
        F.append(f + n)
        n += len(v)
    return (np.vstack(V), np.vstack(F)) if V else (np.zeros((0, 3)), np.zeros((0, 3), int))


MOVE = 0.75                                                      # the body has arrived by this share of the way


def blend(fr, t):
    i = min(int(t), len(fr) - 2)
    return fr[i] + (t - i) * (fr[i + 1] - fr[i])


def moving(w, cid, pose, pad):
    """Padded body and props, one array a frame, and their joint triangles."""
    d = np.load(os.path.join(OUT, "cloth", f"{cid}-{pose}.npz"))
    props = json.loads(str(d["props"]))
    fr = d["frames"].astype(float)
    out = []
    n = len(fr) - 1
    for i in range(n + 1):
        P = blend(fr, min(1.0, i / n / MOVE) * n)
        B = P + D.vertex_normals(P, w.F) * pad[:, None]
        V, F = props_at(props, i / n, floor="floor" in pose)
        out.append(np.vstack([B, V]))
    return out, np.vstack([w.F, F + len(w.P)]), d["shift"]


def layer(w, cid, pose, body, under, gap=0.003, most=0.028):
    """How far clothes already draped stand off the body in this pose, so the next garment lies over them."""
    from finish import Solid
    N = D.vertex_normals(body, w.F)
    out = np.zeros(len(body))
    for n in under:
        p = os.path.join(OUT, "cloth", f"{cid}-{pose}-{n}.npz")
        if not os.path.exists(p):
            raise SystemExit(f"{n} has to be draped before what goes over it: {p}")
        d = np.load(p)
        t, _ = Solid(d["x"].astype(float), d["tri"].astype(int)).ray(body - N * 0.004, N, most + 0.03)
        out = np.maximum(out, np.where(t >= 0, np.clip(t - 0.004, 0, most) + gap, 0))
    # a cloth in soft folds is met at the height of its folds, not in their valleys
    E = w.edges()
    for _ in range(2):
        m = out.copy()
        np.maximum.at(m, E[:, 0], out[E[:, 1]])
        np.maximum.at(m, E[:, 1], out[E[:, 0]])
        out = m
    return w.smooth(out, 5)


def spot(s, piece, x, y):
    """The sewn garment's point nearest to a flat point of one of its pieces."""
    m = s.piece == s.names.index(piece)
    T, Q = s.tri[m].ravel(), s.flat[m].reshape(-1, 2)
    return int(T[np.argmin(np.hypot(Q[:, 0] - x, Q[:, 1] - y))])


def tighten(s, piece, length, body, log=print, stages=10, steps=36):
    """Draw a belt in round the sewn garment, a little at a time, so that the cloth under it gathers as it would."""
    m = s.piece == s.names.index(piece)
    full = s.flat.copy()
    L0 = float(np.ptp(full[m][..., 0]))
    for k in np.geomspace(1, length / L0, stages + 1)[1:]:
        s.flat = full.copy()
        s.flat[m, :, 0] *= k
        s.x = s.cloth(damping=3.0).run([body], steps, label=f"{piece} drawn in to {k * L0:.2f} m")
    return s.x


def by_hand(s, r, C, body, still, led, w, name):
    """Something done to a sewn garment before its wearer moves: a hood pushed back off the head. r["hand"] says which
    points are held and where they go."""
    s.x = D.to_world(C.x)
    ids, path = r["hand"](s, s.x, w)
    C = s.cloth(guided=led, also=ids)
    at = np.zeros((len(path), len(C.pins), 3))
    kept = ~np.isin(C.pins, ids)
    if kept.any():
        at[:, kept] = still[0]
    at[:, np.searchsorted(C.pins, ids)] = path
    C.run([body] * len(path), r.get("hand_steps", 340), targets=at, label=f"{name}: the hood goes back")
    s.x = D.to_world(C.x)
    C = s.cloth(guided=led)
    C.run([body], 150, targets=None if still is None else still[:1], label=f"{name}: let go", quiet=3.0)
    return C


def drape(w, cid, pose, name, log=print, seconds=None, settle=300, save=True):
    """seconds: how long the body takes from the A pose into this one; if not given, longer the further it has to go."""
    r = garment(w, name)
    if r.get("over"):
        last = w.P if pose == "a" else np.load(os.path.join(OUT, "cloth", f"{cid}-{pose}.npz"))["frames"][-1].astype(float)
        r["pad"] = np.maximum(r["pad"], layer(w, cid, pose, last, r["over"]))
    body = w.P + D.vertex_normals(w.P, w.F) * r["pad"][:, None]
    seated = pose != "a" and bool(SPEC[cid]["poses"].get(pose, {}).get("props", {}).get("seat"))
    if seated and name == "trousers":                            # the legs go along with the shins while the knees bend
        low = r["pattern"].info["hem"] + 0.20
        r["pattern"].guides = [(p, lambda P: P[:, 1] < low) for p in ("front_l", "front_r", "back_l", "back_r")]
    s = D.Sewn(r["pattern"], body, w.F, near=r.get("near", ()), log=log, **r.get("sew", {}))
    path = os.path.join(OUT, "cloth", f"{cid}-{pose}-{name}.npz")
    sewn = s.x.copy()
    belt = r.get("belt")                                         # (its piece, its length once tied)
    if belt:                                                     # it lay still while the rest was sewn: let it go
        s.pins = np.setdiff1d(s.pins, np.unique(s.tri[s.piece == s.names.index(belt[0])]))
        more = [(spot(s, *p), spot(s, *q), d, k) for p, q, d, k in r.get("loops", ())]
        s.tacks = (s.tacks or []) + more or None
    if pose == "a":
        if belt:
            tighten(s, *belt, body, log)
        C = s.cloth()
        if r.get("hand"):
            C.run([body], 60, label=f"{name} settles")
            C = by_hand(s, r, C, body, D.to_world(C.x)[C.pins][None] if len(C.pins) else None, False, w, name)
        x = C.run([body], settle, label=f"{name} settles", quiet=r.get("quiet", 2.0))
    else:
        B, F, shift = moving(w, cid, pose, r["pad"])
        if seconds is None:
            m = w.arm < 0.5 if name == "trousers" else np.ones(len(w.P), bool)
            far = np.linalg.norm(B[-1][:len(w.P)] - B[0][:len(w.P)], axis=1)[m].max()
            seconds = float(np.clip(0.35 + 1.5 * far, 0.5, 2.2 if seated else 1.5))
            log(f"  {name}: the body goes {far:.2f} m, in {seconds:.1f} s")
        s.body, s.faces, s.x = B[0], F, s.x + shift
        if belt:
            tighten(s, *belt, B[0], log)
        led = len(s.guided) > 0
        C = s.cloth(guided=led)
        still = D.follow(s.x[C.pins], B[0][:len(w.P)], w.F, [b[:len(w.P)] for b in B]) if len(C.pins) else None
        C.run([B[0]], 60, targets=None if still is None else still[:1], label=f"{name} settles")
        if r.get("hand"):
            C = by_hand(s, r, C, B[0], still, led, w, name)
        fine = r.get("fine")                                     # the last of the way with a finer net, where the folds are to be soft
        k = int(round((len(B) - 1) * (fine.get("at", 0.7) if fine else 1)))
        C.run(B[:k + 1], int(300 * seconds * k / (len(B) - 1)), targets=None if still is None else still[:k + 1], label=f"{name} into {pose}")
        if fine:
            s.body = B[k]
            s.finer(D.to_world(C.x), fine["where"], fine.get("bend", 1.0))
            sewn = np.concatenate([sewn, s.x[len(sewn):]])
            C = s.cloth(guided=led)
            C.run(B[k:], int(300 * seconds * (1 - k / (len(B) - 1))) + 30, targets=None if still is None else still[k:], label=f"{name} on into {pose}, finer")
        if led:
            keep = np.isin(C.pins, s.pins)
            still = still[:, keep] if len(s.pins) else None
            s.x, s.body = D.to_world(C.x), B[-1]
            C = s.cloth()
        x = C.run([B[-1]], settle, targets=None if still is None else still[-1:], label=f"{name} rests", quiet=r.get("quiet", 2.0))
        body = B[-1][:len(w.P)]
    cr = D.crossings(x, s.tri)
    log(f"  {name}: {len(cr)} edges crossing at the end")
    if save:
        s.save(path, x, sewn=sewn.astype(np.float32), uv=s.vert_uv.astype(np.float32), body=body.astype(np.float32))
        log(f"  {path}")
    return s, x


if __name__ == "__main__":
    cid, pose, *names = sys.argv[1:]
    w = Wearer(cid)
    for n in names or WEARS[cid]:
        print(f"{cid} {pose} {n}", flush=True)
        drape(w, cid, pose, n, log=lambda m: print(m, flush=True))
