"""Men's short hair as real Blender hair curves on the exported head, for the cast members the editor's presets
cannot give a man's short cut (agent_a, agent_c, deputy).

The scalp is the head's own skin inside a hairline drawn in a head frame (eye line, face direction): high at the
forehead, a little lower at the temples, short sideburns, over the ears, down to the nape. Strands are rooted on
that skin, combed back on top and down at the sides and back, kept just above the scalp, and get shorter toward
the nape and over the ears (a classic short cut). A thin cap in the hair colour sits under them so skin never shows
through. The curves and cap are parented to the head bone so they follow every pose. Generated geometry only.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import tailor as tl

# hairline height above the eye line (m), by angle round the head: 0 = straight ahead, pi = the nape
_HAIRLINE = [(0.0, 0.068), (0.45, 0.062), (0.75, 0.045), (1.05, 0.028), (1.25, -0.012), (1.38, 0.035),
             (1.65, 0.048), (1.95, 0.03), (2.25, -0.02), (2.7, -0.055), (math.pi, -0.068)]


def _hairline(theta):
    a = abs(theta)
    xs, ys = zip(*_HAIRLINE)
    return float(np.interp(a, xs, ys))


def head_frame(body, eyes):
    """origin between the eyes, unit up, forward (face direction) and side (+x of the character), from the head
    bone's own frame: in the exported rig its local X is the head's up and its local -Y the way the face looks
    (checked on standing exports, where they are world +Z and -Y)."""
    o = np.mean([np.array(e) for e in eyes], axis=0)
    arm = body.arm
    M = np.array((arm.matrix_world @ arm.pose.bones["head"].matrix).to_3x3())
    up = M[:, 0] / np.linalg.norm(M[:, 0])
    fwd = -M[:, 1] / np.linalg.norm(M[:, 1])
    side = np.cross(fwd, up)
    return o, up, fwd, side


def scalp_mask(body, frame, inset=0.0, nape=0.0):
    """nape: lower the hairline at the back by up to this much, onto the neck (long hair's nape)."""
    o, up, fwd, side = frame
    rel = body.co - o
    u, f, s = rel @ up, rel @ fwd, rel @ side
    theta = np.arctan2(s, f)
    line = np.array([_hairline(t) for t in theta]) + inset - nape * np.clip((np.abs(theta) - 2.0) / 1.0, 0, 1)
    head = (body.region == "head") | ((body.region == "neck") & (np.abs(theta) > 2.3) if nape else False)
    # outward-facing skin of the cranium only: away from the head's centre, not the face, ears or mouth
    c = o + up * 0.035 - fwd * 0.075
    d = body.co - c
    outward = np.linalg.norm(d, axis=1) > 0.06
    ears = (np.abs(np.abs(theta) - 1.57) < 0.35) & (u < 0.03) & (np.abs(s) > 0.06)
    return head & outward & (u > line) & ~ears & (u > -0.11 - nape)


def _tangent_flow(p, n, frame):
    """Comb direction at a root: back from the forehead and temples, back over the top, down at the back."""
    o, up, fwd, side = frame
    rel = p - o
    u = rel @ up
    theta = abs(math.atan2(rel @ side, rel @ fwd))
    wb = np.clip((theta - 1.15) / 0.6, 0, 1)            # 0 at the front and temples, 1 behind the ears
    top = np.clip((u - 0.06) / 0.04, 0, 1)              # the top of the head is combed back
    front = -fwd * 0.7 + up * 0.55                       # up off the forehead, then back
    back = -up * 0.9 - fwd * 0.3
    flow = front * (1 - wb) + back * wb
    flow = flow * (1 - top) + (-fwd) * top
    flow = flow - (flow @ n) * n
    nn = np.linalg.norm(flow)
    return flow / nn if nn > 1e-6 else np.cross(n, side)


def grow(body, arm, name, eyes, length_mm, color_hex, count=30000, radius=0.00007, seed=7, material=None,
         taper_nape=0.55, top_boost=1.15):
    rng = np.random.default_rng(seed)
    frame = head_frame(body, eyes)
    o, up, fwd, side = frame
    mask = scalp_mask(body, frame)
    faces = [p for p in body.polys if all(mask[v] for v in p)]
    tris = []
    for p in faces:
        for k in range(1, len(p) - 1):
            tris.append((p[0], p[k], p[k + 1]))
    tris = np.array(tris)
    a, b, c = body.co[tris[:, 0]], body.co[tris[:, 1]], body.co[tris[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    pick = rng.choice(len(tris), count, p=area / area.sum())
    r1, r2 = rng.random(count), rng.random(count)
    sq = np.sqrt(r1)
    roots = a[pick] * (1 - sq)[:, None] + b[pick] * (sq * (1 - r2))[:, None] + c[pick] * (sq * r2)[:, None]
    n_pts = 6
    pos = np.zeros((count, n_pts, 3))
    for i, p in enumerate(roots):
        loc, n, _, _ = body.bvh.find_nearest(Vector(p))
        n = np.array(n)
        rel = p - o
        u = rel @ up
        theta = math.atan2(rel @ side, rel @ fwd)
        # shorter at the nape and over the ears, fuller on top
        back = np.clip((abs(theta) - 1.2) / 1.9, 0, 1)
        low = np.clip((0.05 - u) / 0.1, 0, 1)
        L = length_mm / 1000 * (1 - (1 - taper_nape) * max(back * low, low * 0.7)) * \
            (top_boost if u > 0.07 else 1.0) * rng.uniform(0.75, 1.2)
        flow = _tangent_flow(p, n, frame)
        lift = rng.uniform(0.1, 0.3)
        vol = 1.1 if u > 0.07 else (0.55 + 0.45 * np.clip((u + 0.03) / 0.1, 0, 1))
        cur = np.array(p, float)
        pos[i, 0] = cur
        step = L / (n_pts - 1)
        for k in range(1, n_pts):
            d = flow * (1 - lift * (1 - k / n_pts)) + n * lift * (1 - k / (n_pts - 1)) * 0.8
            d /= np.linalg.norm(d)
            cur = cur + d * step
            loc, nn, _, _ = body.bvh.find_nearest(Vector(cur))
            # lie on the head: each point at a set height above the skin (layers build up toward the tips),
            # a little fuller on top, close at the sides and nape
            hk = (0.0007 + 0.0011 * k * vol) * rng.uniform(0.8, 1.2)
            cur = np.array(loc + nn * hk)
            pos[i, k] = cur
            flow = _tangent_flow(cur, np.array(nn), frame) * 0.6 + flow * 0.4
            flow /= np.linalg.norm(flow)
    cv = bpy.data.hair_curves.new(name)
    cv.add_curves([n_pts] * count)
    cv.position_data.foreach_set("vector", pos.reshape(-1).astype(np.float32))
    rad = cv.attributes.new("radius", "FLOAT", "POINT")
    taper = np.tile(np.linspace(1.0, 0.35, n_pts), count) * radius
    rad.data.foreach_set("value", taper.astype(np.float32))
    ob = bpy.data.objects.new(name, cv)
    bpy.context.scene.collection.objects.link(ob)
    mat = material or hair_material(name + " hair", color_hex)
    cv.materials.append(mat)
    cap = scalp_cap(body, frame, name + "_cap", mat_cap(name + " cap", color_hex))
    for x in (ob, cap):
        mw = x.matrix_world.copy()
        x.parent = arm
        x.parent_type = "BONE"
        x.parent_bone = "head"
        x.matrix_world = mw
    return ob, cap


def scalp_cap(body, frame, name, material, nape=0.0, skinned=False):
    """The scalp under the hair, 0.4 mm out and inset 6 mm from the hairline, in a dark hair-coloured matte.
    skinned: the cap wears the skin's own weights (it reaches down the nape, which bends with the neck) instead
    of riding the head bone, and sits 1.2 mm out."""
    mask = scalp_mask(body, frame, inset=0.006, nape=nape)
    s = tl.from_body(body, mask)
    if skinned:
        tl.keep_components(s, min_verts=50)
        s.co += s.normals() * 0.0012
        return tl.to_object(s, name, body, material, thickness=0.0, regions=("head", "neck", "torso"))
    s.co += s.normals() * 0.0004
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in s.co], [], s.faces)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(material)
    return ob


def hair_material(name, hexstr):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    try:
        h.parametrization = "COLOR"
    except Exception:
        pass
    h.inputs["Color"].default_value = (*tl.srgb(hexstr), 1)
    h.inputs["Roughness"].default_value = 0.42
    h.inputs["Radial Roughness"].default_value = 0.6
    h.inputs["Coat"].default_value = 0.05
    nt.links.new(h.outputs[0], out.inputs["Surface"])
    m["cast_kind"] = "hair"
    return m


def mat_cap(name, hexstr):
    m = bpy.data.materials.new(name)
    p = m.node_tree.nodes.get("Principled BSDF")
    c = tl.srgb(hexstr)
    p.inputs["Base Color"].default_value = (c[0] * 0.6, c[1] * 0.6, c[2] * 0.6, 1)
    p.inputs["Roughness"].default_value = 0.8
    m["cast_kind"] = "hair"
    return m
