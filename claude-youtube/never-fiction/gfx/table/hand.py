"""A hand at the table: a right hand and its sleeve, posed in code, lit live by engine.py.

The body it belongs to was made in the cast's own folder, outside this repository, and stays there: character.glb of a cast package (CAST,
default /home/user/cast/out/pkg). The piece below the elbow is cut out of it once and kept beside it (HAND_CACHE). Only poses and light are ours.

    h = Hand(engine, sleeve=(r, g, b))
    h.items(at, along, back, **pose)      -> two things for a shot's moving(t)
        at      where the middle of the knuckles' row stands, mm        along, back   the way the fingers point; the way the back of the hand looks
        pose    index, middle, ring, pinky = (knuckle, middle joint, last joint[, spread]), thumb = (root, roll, middle, last), degrees from the
                hand at rest (+ bends it); wrist = (bend, to the side, roll) of the arm against the hand
    h.tip(name)                           -> where a fingertip's pad stands now, mm
"""
import json
import os
import struct
from pathlib import Path
import cv2
import numpy as np
from gl3 import MM

CAST = Path(os.environ.get("CAST", "/home/user/cast/out/pkg")); KEEP = Path(os.environ.get("HAND_CACHE", CAST.parent / "gfx")); FINGERS = ("index", "middle", "ring", "pinky")


def cut(name):
    """The right arm below the elbow out of a package's character.glb: skin, sleeve, bones, pictures."""
    f = CAST / name / "character.glb"; o = KEEP / f"hand_{name}.npz"
    if o.exists() and o.stat().st_mtime > f.stat().st_mtime: return np.load(o, allow_pickle=True)
    b = f.read_bytes(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[20 + n + 8:]; N = j["nodes"]; up = {c: i for i, q in enumerate(N) for c in q.get("children", [])}

    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; d = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]; s = v.get("byteStride", 0) or np.dtype(d).itemsize * k
        return np.ndarray((a["count"], k), d, B, v.get("byteOffset", 0) + a.get("byteOffset", 0), (s, np.dtype(d).itemsize)).copy()

    def image(t): v = j["bufferViews"][j["images"][j["textures"][t]["source"]]["bufferView"]]; o = v.get("byteOffset", 0); return cv2.imdecode(np.frombuffer(B[o:o + v["byteLength"]], np.uint8), cv2.IMREAD_COLOR)
    out = {}
    for what, mesh in (("skin", "Fitted body"), ("sleeve", None)):
        nd = next(q for q in N if q.get("mesh") is not None and "skin" in q and (q["name"] == mesh if mesh else any("JOINTS_0" in p["attributes"] for p in j["meshes"][q["mesh"]]["primitives"]) and any(w in q["name"].lower() for w in ("hoodie", "jumper", "knit", "shirt", "sweat", "top", "cardigan"))))
        sk = j["skins"][nd["skin"]]; names = [N[k]["name"] for k in sk["joints"]]; rest = np.linalg.inv(acc(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)); arm = np.array([q.endswith("_r") and "toe" not in q and any(w in q for w in ("hand", "wrist", "lowerarm", "thumb", *FINGERS)) for q in names])
        p = j["meshes"][nd["mesh"]]["primitives"]; at = p[0]["attributes"]; X, Nn, U, J, W = (acc(at[k]).astype(float) for k in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0")); J = J.astype(int); W /= W.sum(1, keepdims=True); keep = (W * arm[J]).sum(1) > .93
        I = np.concatenate([acc(q["indices"]).reshape(-1, 3) for q in p]).astype(int); I = I[keep[I].all(1)]; used = np.unique(I); new = np.full(len(X), -1); new[used] = np.arange(len(used)); ids = np.nonzero(arm)[0]; to = np.full(len(names), 0); to[ids] = np.arange(len(ids)); w = W[used] * arm[J[used]]; w /= w.sum(1, keepdims=True)
        out.update({f"{what}_x": X[used], f"{what}_n": Nn[used], f"{what}_uv": U[used], f"{what}_i": new[I], f"{what}_j": to[J[used]], f"{what}_w": w, f"{what}_names": np.array([names[i] for i in ids]), f"{what}_rest": rest[ids], f"{what}_up": np.array([N[up[sk["joints"][i]]]["name"] for i in ids])})
        m = j["materials"][p[0]["material"]]; q = m["pbrMetallicRoughness"]; print(what, nd["name"], len(used), "corners", json.dumps({k: v for k, v in q.items() if "Texture" in k})[:300])
        if what == "skin": out["colour"] = image(q["baseColorTexture"]["index"]); out["rough"] = image(q["metallicRoughnessTexture"]["index"])[..., 1]
        else: out["cloth"] = image(q["baseColorTexture"]["index"]); out["cloth_by"] = np.array(q["baseColorTexture"].get("extensions", {}).get("KHR_texture_transform", {}).get("scale", (1, 1)), float)
    KEEP.mkdir(parents=True, exist_ok=True); np.savez(o, **out); return np.load(o, allow_pickle=True)


def turn(axis, deg):
    """Rotation about one of a bone's own axes, 4 x 4."""
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); i, k = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]; m = np.eye(4); m[i, i] = m[k, k] = c; m[i, k], m[k, i] = -s, s; return m


class Hand:
    def __init__(s, e, name="student-a", sleeve=(.045, .048, .055), skin=(1.0, 1.0, 1.0), tag=""):
        z = cut(name); s.e, s.tag = e, tag; s.g = {k: dict(x=np.c_[z[k + "_x"], np.ones(len(z[k + "_x"]))], n=z[k + "_n"], uv=np.c_[z[k + "_uv"][:, 0], 1 - z[k + "_uv"][:, 1]], i=z[k + "_i"].astype("i4"), j=z[k + "_j"], w=z[k + "_w"], names=list(z[k + "_names"]), inv=np.linalg.inv(z[k + "_rest"])) for k in ("skin", "sleeve")}
        q = s.g["skin"]; s.rest = {n: m for n, m in zip(z["skin_names"], z["skin_rest"])}; s.up = dict(zip(z["skin_names"], z["skin_up"])); s.local = {n: np.linalg.inv(s.rest[s.up[n]]) @ s.rest[n] for n in s.rest if s.up[n] in s.rest}; s.order = []
        while len(s.order) < len(s.rest): s.order += [n for n in s.rest if n not in s.order and (s.up[n] in s.order or s.up[n] not in s.rest)]
        s.knuckles = s.local["middle_metacarpal_r"] @ s.local["middle_01_r"]; X = q["x"]; r = s.rest["middle_03_r"]; s.now = {}
        if "skin_c" not in e.tx: e.tx["skin_c"] = e.tex(np.dstack([z["colour"][..., ::-1], z["rough"]]), srgb=True); e.tx["cloth_c"] = e.tex(z["cloth"][..., ::-1].copy(), srgb=True, repeat=True)
        s.mat = dict(skin=dict(kind=8, tex="skin_c", base=skin, rough=1.0, spec=.028), sleeve=dict(kind=9, tex="cloth_c", base=sleeve, rough=.85, spec=.02, size=tuple(z["cloth_by"])))

    def bones(s, at, along, back, index=(0, 0, 0), middle=(0, 0, 0), ring=(0, 0, 0), pinky=(0, 0, 0), thumb=(0, 0, 0, 0), wrist=(0, 0, 0)):
        f = np.array(along, float); f /= np.linalg.norm(f); d = np.array(back, float); d = d - f * (d @ f); d /= np.linalg.norm(d); own = {}
        for n, a in zip(FINGERS, (index, middle, ring, pinky)): own[n + "_01_r"] = turn("y", a[3] if len(a) > 3 else 0) @ turn("z", a[0]); own[n + "_02_r"] = turn("z", a[1]); own[n + "_03_r"] = turn("z", a[2]); [own.__setitem__(f"{n}_0{k}_half_r", turn("z", -a[k - 1] / 2)) for k in (1, 2, 3)]
        own["thumb_01_r"] = turn("x", thumb[1]) @ turn("z", thumb[0]); own["thumb_02_r"] = turn("z", thumb[2]); own["thumb_03_r"] = turn("z", thumb[3]); own["thumb_02_half_r"], own["thumb_03_half_r"] = turn("z", -thumb[2] / 2), turn("z", -thumb[3] / 2)
        H = np.eye(4); H[:3, 0], H[:3, 1], H[:3, 2] = -f, d, np.cross(-f, d); k = s.knuckles; r = s.rest["hand_r"][:3, :3].T @ (s.rest["middle_01_r"][:3, 3] - s.rest["hand_r"][:3, 3]); ax = -r / np.linalg.norm(r); y = np.array((0, 1.0, 0)); y -= ax * (y @ ax); y /= np.linalg.norm(y); own_ = np.eye(4); own_[:3, :3] = np.stack([ax, y, np.cross(ax, y)], 1)      # the hand's own straight line: wrist to middle knuckle
        G = {"hand_r": H @ np.linalg.inv(own_)}; G["hand_r"][:3, 3] = np.array(at, float) * MM - G["hand_r"][:3, :3] @ k[:3, 3]; w = turn("z", wrist[0]) @ turn("y", wrist[1]) @ turn("x", wrist[2]); G["lowerarm_r"] = G["hand_r"] @ np.linalg.inv(s.local["hand_r"] @ w)
        for n in s.order:
            if n not in G: G[n] = G[s.up[n]] @ s.local[n] @ own.get(n, np.eye(4))
        return G

    def items(s, at, along, back, **pose):
        s.now = G = s.bones(at, along, back, **pose); o = []
        for k, q in s.g.items():
            T = np.stack([G.get(n, G["lowerarm_r"] @ np.linalg.inv(s.rest["lowerarm_r"]) @ s.rest.get(n, np.eye(4))) @ i for n, i in zip(q["names"], q["inv"])]); m = np.einsum("vk,vkab->vab", q["w"], T[q["j"]]); p = np.einsum("vab,vb->va", m, q["x"])[:, :3]; n = np.einsum("vab,vb->va", m[:, :3, :3], q["n"]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
            s.e.put(f"hand_{k}{s.tag}", np.c_[p, n, q["uv"]].astype("f4"), q["i"]); o.append(dict(mesh=f"hand_{k}{s.tag}", M=np.eye(4), mat=s.mat[k]))
        return o

    def tip(s, finger): m = s.now[f"{finger}_03_r"]; return (m[:3, 3] - m[:3, 0] * (.022 if finger != "thumb" else .027) - m[:3, 1] * .006) / MM


# ---------------------------------------------------------------- how a hand finds its hold
FREE = [(f, k) for f in FINGERS for k in range(4)] + [("thumb", k) for k in range(4)]
EASY = dict(index=(22, 30, 14, 0), middle=(26, 34, 16, 0), ring=(30, 36, 18, 0), pinky=(32, 36, 18, 0), thumb=(4, 8, 10, 8))
SPAN = dict(finger=((-25, 85), (-5, 100), (-10, 65), (-14, 14)), thumb=((-35, 40), (-35, 45), (-12, 50), (-15, 70)))


def fit(h, tips, at, along, back, pose=None, box=None, root=None, wrist=(0, 0, 0), hold_at=4.0, free_at=True, rounds=26):
    """The pose in which fingertips stand where they are wanted. tips: {finger: (x, y, z[, nx, ny, nz])} in mm, where the pad touches and which way
    it presses; box: (half x, half y, half z) of a thing round the origin that no finger may enter. All in the frame of root (a 4 x 4, or the
    table). Returns dict(at, along, back, index=..., ..., wrist) for Hand.items, still in that frame: see placed()."""
    p0 = {**EASY, **(pose or {})}; x0 = np.array([0, 0, 0, 0, 0, 0] + [(list(p0[f]) + [0])[k] for f, k in FREE], float); R0 = np.stack([np.array(along, float) / np.linalg.norm(along), np.array(back, float)], 0); R0[1] -= R0[0] * (R0[0] @ R0[1]); R0[1] /= np.linalg.norm(R0[1])
    lo = np.array([-60] * 3 + [-50] * 3 + [SPAN["thumb" if f == "thumb" else "finger"][k][0] for f, k in FREE], float); hi = np.array([60] * 3 + [50] * 3 + [SPAN["thumb" if f == "thumb" else "finger"][k][1] for f, k in FREE], float)

    def full(x):
        r = turn("x", x[3])[:3, :3] @ turn("y", x[4])[:3, :3] @ turn("z", x[5])[:3, :3]; d = {f: [0, 0, 0, 0] for f in (*FINGERS, "thumb")}
        for (f, k), v in zip(FREE, x[6:]): d[f][k] = v
        return dict(at=np.array(at, float) + x[:3], along=r @ R0[0], back=r @ R0[1], wrist=wrist, **{f: tuple(v) for f, v in d.items()})

    def miss(x):
        q = full(x); G = h.now = h.bones(**q); e = []
        for f, t in tips.items():
            e += list((h.tip(f) - np.array(t[:3])) * .9)
            if len(t) > 3: n = -G[f"{f}_03_r"][:3, 1]; e += list((n - np.array(t[3:]) / np.linalg.norm(t[3:])) * 5.0)
        if box is not None:
            b = np.array(box, float)
            for f in (*FINGERS, "thumb"):
                P = [G[f"{f}_0{k}_r"][:3, 3] / MM for k in (1, 2, 3)]; P = P[1:] if f == "thumb" else P; r = 9.5 if f == "thumb" else 8.0
                for a in P + [(P[i] + P[i + 1]) / 2 for i in range(len(P) - 1)]: d = np.abs(a) - b; out = np.linalg.norm(np.maximum(d, 0)) + min(d.max(), 0); e.append(max(r - out, 0) * 1.3)
        return np.array(e + list((x[:3]) / (12.0 if free_at else .2)) + list(x[3:6] / (14.0 if free_at else .5)) + list((x[6:] - x0[6:]) / (hold_at * 6.0)))
    x, lam, r = x0.copy(), 3.0, miss(x0)
    for _ in range(rounds):
        J = np.stack([(miss(x + np.eye(len(x))[i] * .5) - r) / .5 for i in range(len(x))], 1); A = J.T @ J; step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-3), -J.T @ r); y = np.clip(x + step, lo, hi); q = miss(y)
        if q @ q < r @ r: x, r, lam = y, q, lam * .4
        else: lam *= 4
    o = full(x); h.now = h.bones(**o); print("hold:", {f: round(float(np.linalg.norm(h.tip(f) - np.array(t[:3]))), 1) for f, t in tips.items()}, "mm from where they should touch", flush=True); return o


def placed(o, root):
    """A pose found by fit(), carried along by the thing it holds (root: 4 x 4 in metres)."""
    return dict(o, at=(root @ np.r_[np.array(o["at"]) * MM, 1])[:3] / MM, along=root[:3, :3] @ o["along"], back=root[:3, :3] @ o["back"])


def between(a, b, u):
    """From one pose to another (0..1); the ways of pointing are turned, not shrunk."""
    w = lambda k: np.array(a[k], float) * (1 - u) + np.array(b[k], float) * u; return {k: w(k) for k in a}
