"""Dark skin is paler in the palm, but the change is a soft one. The editor's picture of the skin begins the palm with a hard edge:
here its paleness runs out over two to three centimetres at the wrist and round the edge of the hand, and is as strong as asked.

    import palms
    palms.soften(body, cid, keep=0.67)          keep: how much of the editor's paleness is left in the middle of the palm
"""
import json
import os

import bpy
import numpy as np

OUT = os.environ.get("CAST_OUT", "/home/user/cast/out")
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)      # noqa: E731
smooth = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip(t, 0, 1))                    # noqa: E731


def palm_side(S, T, J):
    """For every point of the skin in the A pose: 0 away from the palm, 1 in it, softly between; and how far beyond the wrist it is."""
    n = np.cross(S[T[:, 1]] - S[T[:, 0]], S[T[:, 2]] - S[T[:, 0]])
    N = unit(np.stack([np.bincount(T.ravel(), np.repeat(n[:, k], 3), len(S)) for k in range(3)], 1))
    w, along = np.zeros(len(S)), np.full(len(S), -1.0)
    for sd, sg in (("l", 1), ("r", -1)):
        j = lambda n: J[f"{n}_{sd}"]                               # noqa: E731, B023
        H, I, P = j("hand"), j("index_01"), j("pinky_01")
        a, palm = unit(j("middle_01") - H), -sg * unit(np.cross(I - H, P - H))
        s = (S - H) @ a
        mine = np.flatnonzero((np.linalg.norm(S - H, axis=1) < 0.24) & (s > -0.06) & (S[:, 0] * sg > 0.2))
        X = S[mine]
        best, face = np.linalg.norm(X - H - np.clip((X - H) @ a, 0, 0.07)[:, None] * a, axis=1) - 0.012, np.broadcast_to(palm, X.shape).copy()
        for f in ("thumb", "index", "middle", "ring", "pinky"):
            A, B = j(f"{f}_02" if f == "thumb" else f"{f}_01"), j(f"{f}_03")
            t, far = unit(B - A), np.linalg.norm(B - A) + 0.03
            look = palm if f != "thumb" else palm * 0.6 + unit(I - A)
            q = np.clip((X - A) @ t, 0, far)
            r = np.linalg.norm(X - A - q[:, None] * t, axis=1)
            new = r < best
            best[new], face[new] = r[new], unit(look - (look @ t) * t)
        w[mine] = smooth(((N[mine] * face).sum(1) + 0.08) / 1.0) * smooth((s[mine] + 0.002) / 0.032)
        along[mine] = s[mine]
    near = along > -1                                              # spread over the mesh, about a centimetre
    E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    E = E[near[E].all(1)]
    E = np.vstack([E, E[:, ::-1]])
    n = np.maximum(np.bincount(E[:, 0], minlength=len(S)), 1)
    for _ in range(14):
        w = np.where(near, 0.5 * w + 0.5 * np.bincount(E[:, 0], w[E[:, 1]], len(S)) / n, 0)
    return w, along


def soften(body, cid, keep=0.67):
    d = np.load(os.path.join(OUT, "cloth", f"{cid}-a.npz"))
    J = {k: np.array(v, float) for k, v in json.loads(str(d["joints"])).items()}
    me = body.data
    assert len(me.vertices) == len(d["skin"]), "another skin than the one that was measured"
    w, along = palm_side(d["skin"].astype(float), d["skin_faces"].astype(int), J)
    mat = next(m for m in me.materials if m and m.name.split(".")[0] == "Character surface")
    nt = mat.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    src = b.inputs["Base Color"].links[0].from_socket
    image = max((n.image for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and n.image.colorspace_settings.name == "sRGB"), key=lambda i: i.size[0] * (i.size[0] == 2 * i.size[1]))
    W, Hh = image.size
    px = np.empty(W * Hh * 4, np.float32)
    image.pixels.foreach_get(px)
    px = px.reshape(Hh, W, 4)
    uv, vi = np.empty(2 * len(me.loops), np.float32), np.empty(len(me.loops), np.int32)
    me.uv_layers[0].uv.foreach_get("vector", uv)
    me.loops.foreach_get("vertex_index", vi)
    uv = uv.reshape(-1, 2)
    c = px[np.clip((uv[:, 1] * Hh).astype(int), 0, Hh - 1), np.clip((uv[:, 0] * W).astype(int), 0, W - 1), :3]
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    base, pale = np.median(c[(along[vi] > -0.055) & (along[vi] < -0.030)], 0), np.median(c[w[vi] > 0.9], 0)
    lum = np.array([0.2126, 0.7152, 0.0722])
    lo, hi = float(base @ lum), float(pale @ lum)
    print(f"PALMS {cid}: forearm {base.round(3).tolist()}, palm {pale.round(3).tolist()} (times {hi / lo:.2f}), {keep:.2f} of the difference kept")
    if hi < 1.25 * lo:
        return
    at = me.attributes.new("palm_cut", "FLOAT", "POINT")
    at.data.foreach_set("value", np.where(along > -1, 1 - keep * w, 0).astype(np.float32))

    def math(op, x, y, clamp=False):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation, n.use_clamp = op, clamp
        for i, v in enumerate((x, y)):
            if hasattr(v, "is_output"):
                nt.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[0]
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(src, bw.inputs[0])
    cut = nt.nodes.new("ShaderNodeAttribute")
    cut.attribute_name = "palm_cut"
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[2].default_value = (*(base / pale), 1)
    nt.links.new(math("MULTIPLY", math("DIVIDE", math("SUBTRACT", bw.outputs[0], lo), hi - lo, True), cut.outputs["Fac"]), mix.inputs[0])
    nt.links.new(src, mix.inputs[1])
    nt.links.new(mix.outputs[0], b.inputs["Base Color"])
