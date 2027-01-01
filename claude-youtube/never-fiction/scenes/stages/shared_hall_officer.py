"""0.04a: an officer waits on the landing, his back to us, before the shut door with the white light under it. The camera comes up the
last steps a little; he shifts his weight to the other foot and breathes; the patrol car's blue goes slowly over wall, door and him.

    heavy <bpy python> -I scenes/stages/shared_hall_officer.py -- look  <out.png> [--res 640x360] [--spp 12] [--box x0,y0,x1,y1] [--pose 0]
    heavy <bpy python> -I scenes/stages/shared_hall_officer.py -- plate <folder> 0|1 [--spp 24]        first and last picture, base and blue
    heavy <bpy python> -I scenes/stages/shared_hall_officer.py -- hand|head <folder>                  that part of him anew, in both
    heavy <bpy python> -I scenes/stages/shared_hall_officer.py -- torch <folder> [--res 1280x720] [--spp 24]   the light of his torch (film: --torch gain)
    light <bpy python> -I scenes/stages/shared_hall_officer.py -- shape <folder>                       the place and him as triangles, no drawing
    heavy <graphics python> scenes/stages/shared_hall_officer.py film <folder> <out.mp4> [--seconds 6.1] [--still t out.png] [--sheet out.png]

<folder> lies under /home/user/cast (his shape does not belong in the project), with a copy of his file, so that all passes have the same man:
CAST_OUT=<folder> for the Blender ones. The film is made from two pictures, the first and the last: every picture between is found on the real shapes, each point of wall,
banister and officer looked up where it lies in the first and in the last, whichever sees it, and mixed. So the banister passes before
the door as it must, and he moves as a body, not as a cut-out. way() is his movement, the same in Blender and here.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UP, LONG = 2.60, 5.40
SPOT = (0.70, 4.92, 16.0)                                                                     # x, y, the way he faces (degrees right of +y)
CAMS = (dict(loc=(1.62, 2.48, UP + 0.84), az=-9.5, el=0.0, lens=22, shift=0.004), dict(loc=(1.605, 2.54, UP + 0.89), az=-9.5, el=0.0, lens=22, shift=0.004))
BASE = ("bulb", "pane", "street", "air", "line0", "line1", "line2", "rise_left", "rise_right", "bounce")
MIX = dict(rise_left=0.60, rise_right=0.20, bounce=1.3)
PART = dict(hand=(0.435, 0.405, 0.505, 0.545), head=(0.345, 0.030, 0.428, 0.190))               # of the picture, from its top left
BACK = 2.6                                                                                    # the silver bands in the blue light, white paper = 0.8
step = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))          # noqa: E731


def way(P, s=0.0, breath=0.0, head=0.0):
    """Where the points of the man at rest (world) are when his weight has gone to his right foot (s 0..1), with his breath (0..1) and
    his head a little further to the door (0..1). Nothing under the ankle moves."""
    a = math.radians(180 - SPOT[2])
    ca, sa = math.cos(a), math.sin(a)
    X, Y = P[:, 0] - SPOT[0], P[:, 1] - SPOT[1]
    x, y, z = ca * X + sa * Y, -sa * X + ca * Y, P[:, 2] - UP                                     # his own axes: +x his left, -y before him, z up
    leg, body = np.clip((z - 0.10) / 0.86, 0, 1), np.clip((z - 0.96) / 0.85, 0, 1)
    dx = -0.036 * s * (leg ** 1.1 - 0.40 * body)
    dy = 0.006 * s * leg * np.clip(1 - body, 0, 1)
    dz = s * 0.055 * np.clip(x, -0.3, 0.3) * step(0.80, 1.35, z) * (1 - step(1.50, 1.62, z))       # the shoulders level themselves against the hips
    dz = dz + 0.0055 * breath * step(1.02, 1.42, z)
    k = 1 + 0.012 * breath * step(1.0, 1.2, z) * (1 - step(1.42, 1.52, z))
    w = np.radians(2.2 * s * step(0.95, 1.45, z) + (2.5 * head - 1.0 * s) * step(1.53, 1.66, z))   # a turn to his right: clockwise from above
    x, y = x * k, y * k
    x, y = np.cos(w) * x + np.sin(w) * y + dx, -np.sin(w) * x + np.cos(w) * y + dy
    z = z + dz
    return np.stack([ca * x - sa * y + SPOT[0], sa * x + ca * y + SPOT[1], z + UP], 1).astype(np.float32)


POSES = (dict(s=0.0, breath=0.0, head=0.0), dict(s=1.0, breath=0.0, head=1.0))


# ---------------------------------------------------------------- Blender
def scene(pose=0):
    for p in (os.path.join(HERE, "..", "..", "..", "noir-kit"), os.path.join(HERE, ".."), HERE):
        sys.path.insert(0, p)
    import bpy
    import setkit as sk
    import cast_link
    import detail
    import drive_night_geo as g
    import shared_hall as m
    import shared_hall_mats as mm
    sk.reset()
    m.SPOTS["landing"] = dict(officer_a=(SPOT[0], SPOT[1], UP, SPOT[2]))
    m.build(cast=False)
    detail.dress("shared_hall", "landing")
    m.stand("landing")
    if not bpy.data.objects.get("side_sill"):                                                      # the carpet goes on under the side door
        g.obj("side_sill", g.mesh("side_sill", [(1.86, 4.30, UP + 0.0004), (2.10, 4.30, UP + 0.0004), (2.10, 5.20, UP + 0.0004), (1.86, 5.20, UP + 0.0004), (2.10, 4.30, UP + 0.3), (2.10, 5.20, UP + 0.3)],
                                  polys=[(0, 1, 2, 3), (1, 4, 5, 2)], mats=mm.carpet(kind="hall")))
    p = cast_link.place("officer_a", "stand", at="officer_a_spot")
    near = g.area("bounce", (1.83, 4.15, UP + 1.15), (0.9, 1.3), 1.0, (0.86, 0.95, 1.0), (SPOT[0], SPOT[1], UP + 1.35), glossy=False)
    near.light_linking.receiver_collection = bpy.data.collections.new("only him")                 # what the pale wall beside us gives back, on him alone: the walls have theirs already
    for q in p.objects:
        near.light_linking.receiver_collection.objects.link(q)
    m.lt.group("bounce", near)
    p.torch(0)
    man = freeze(bpy, p)
    for o in p.objects:
        if o.type == "MESH" and o.name == "officer_a_jacket":                                          # navy and matt, with silver bands: his jacket in every scene
            o.data.materials[0] = mm.fabric("#161B26", 900, 0.75, 0.16, 0.12, tag="officer jacket")
        elif o.type == "MESH" and "_tape_" in o.name:
            o.data.materials[0] = bands(bpy)
    move(man, **POSES[pose])
    return bpy, sk, m, p, man


def bands(bpy, back=None):
    """The silver bands send a light back to where it comes from: a matt surface that always faces the patrol car's lamps. `back` is
    how much brighter than white paper they are to that blue light (the base light finds them grey)."""
    mt = bpy.data.materials.get("silver band")
    if mt is None:
        mt = bpy.data.materials.new("silver band")
        mt.use_nodes = True
        t = mt.node_tree
        t.nodes.clear()
        geo = t.nodes.new("ShaderNodeNewGeometry")
        way_ = t.nodes.new("ShaderNodeVectorMath")
        way_.operation = "SUBTRACT"
        way_.inputs[0].default_value = (1.27, 2.02, UP - 0.03)                                          # between the two lamps of SWEEP
        t.links.new(geo.outputs["Position"], way_.inputs[1])
        one = t.nodes.new("ShaderNodeVectorMath")
        one.operation = "NORMALIZE"
        t.links.new(way_.outputs[0], one.inputs[0])
        d, g, a, out = (t.nodes.new(k) for k in ("ShaderNodeBsdfDiffuse", "ShaderNodeBsdfDiffuse", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
        d.name, a.name = "back", "how"
        t.links.new(one.outputs[0], d.inputs["Normal"])
        g.inputs["Color"].default_value = (0.15, 0.16, 0.17, 1)
        t.links.new(g.outputs[0], a.inputs[1])
        t.links.new(d.outputs[0], a.inputs[2])
        t.links.new(a.outputs[0], out.inputs["Surface"])
    t = mt.node_tree.nodes
    t["back"].inputs["Color"].default_value = (*((back or 0.45),) * 3, 1)
    t["how"].inputs["Fac"].default_value = 0.85 if back else 0.10
    return mt


def freeze(bpy, p):
    """Him as plain points at rest: [(object, world points, inverse matrix)], the jumper only where one may see it."""
    dg = bpy.context.evaluated_depsgraph_get()
    inv = lambda M: np.linalg.inv(np.array(M))                                                     # noqa: E731
    J = {k: np.array(p.joint(k)) for k in ("lowerarm_l", "hand_l", "lowerarm_r", "hand_r", "neck_01")}
    fresh, out = {}, []
    for o in p.objects:
        if o.type == "MESH" and not o.hide_render:
            fresh[o] = (bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg), o.matrix_world.copy())
        elif o.type == "CURVES" and not o.hide_render:
            e = o.evaluated_get(dg).data
            q = np.empty(3 * len(e.points), np.float32)
            e.points.foreach_get("position", q)
            fresh[o] = (q.reshape(-1, 3), o.matrix_world.copy())
    jacket = None
    for o, (d, M) in fresh.items():
        o.modifiers.clear()
        o.parent = None
        o.matrix_world = M
        if o.type == "MESH":
            o.data = d
            if o.name == "officer_a_jacket":
                jacket = points(o)
    for o in fresh:
        if o.name.startswith("Slouch knit"):
            trim(bpy, o, jacket, J)
    for o in fresh:
        if o.name == "officer_a_jacket":
            under_bands(o, [q for q in fresh if "_tape_" in q.name], np.array(p.root.matrix_world)[:3, 3], J)
    for o, (d, M) in fresh.items():
        A = np.array(M)
        q = points(o) if o.type == "MESH" else d @ A[:3, :3].T + A[:3, 3]
        out.append((o, q.astype(np.float32), inv(M)))
    return out


def points(o):
    q = np.empty(3 * len(o.data.vertices), np.float32)
    o.data.vertices.foreach_get("co", q)
    A = np.array(o.matrix_world)
    return q.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]


def under_bands(jacket, bands_, root, J):
    """No fold of the jacket may come through a silver band: what stands above a band goes three millimetres under it."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    P = points(jacket)
    for o in bands_:
        B = points(o)
        t = BVHTree.FromPolygons([Vector(v) for v in B], [tuple(f.vertices) for f in o.data.polygons])
        d = o.name.rsplit("_", 1)[1]
        if "sleeve" in o.name:
            a, n = J["lowerarm_" + d], J["hand_" + d] - J["lowerarm_" + d]
        else:
            a, n = root, np.array((0.0, 0.0, 1.0))
        n = n / np.linalg.norm(n)
        lo, hi, moved = B.min(0) - 0.025, B.max(0) + 0.025, 0
        for i in np.flatnonzero(np.all((P > lo) & (P < hi), axis=1)):
            at, nor, _, far = t.find_nearest(Vector(P[i]), 0.022)
            if at is None:
                continue
            at, nor = np.array(at), np.array(nor)
            out = at - a - ((at - a) @ n) * n
            nor = nor if nor @ out > 0 else -nor
            v = P[i] - at
            h = v @ nor
            if h > -0.003 and np.linalg.norm(v - h * nor) < 0.0015:
                P[i] += nor * (-0.003 - h)
                moved += 1
        print(f"  {o.name}: {moved} points of the jacket laid under it", flush=True)
    A = np.linalg.inv(np.array(jacket.matrix_world))
    jacket.data.vertices.foreach_set("co", (P @ A[:3, :3].T + A[:3, 3]).astype(np.float32).ravel())
    jacket.data.update()


def trim(bpy, o, jacket, J):
    """The jumper comes through the jacket here and there: take away what the jacket covers, keep collar and cuffs, and tuck the cuffs
    into the sleeves."""
    import bmesh
    P = points(o)
    keep = (np.linalg.norm(P[:, :2] - J["neck_01"][:2], axis=1) < 0.085) & (P[:, 2] > J["neck_01"][2] + 0.01)
    for d in "lr":
        a, b = J["lowerarm_" + d], J["hand_" + d]
        L = np.linalg.norm(b - a)
        n = (b - a) / L

        def polar(Q):
            t = (Q - a) @ n
            c = a + t[:, None] * n
            return t, np.linalg.norm(Q - c, axis=1), c
        t, r, _ = polar(jacket)
        arm = (t > 0.10) & (t < L + 0.02) & (r < 0.060)
        hem = np.percentile(t[arm], 99.7)
        wide = np.percentile(r[arm & (t > hem - 0.02)], 30)
        t, r, c = polar(P)
        k = (t > hem - 0.030) & (r < 0.12) & (t < (L + 0.16 if d == "l" else -9))                      # the right wrist is bare: the cuff hung over the hand that holds the torch
        most = np.where(t < hem + 0.004, wide * 0.86, wide * 0.86 + (t - hem - 0.004) * 0.35)
        f = np.minimum(1.0, most / np.maximum(r, 1e-6))
        P = np.where(k[:, None], c + (P - c) * f[:, None], P)
        keep |= k
        print(f"  cuff {d}: sleeve ends {hem - L:+.3f} m from the wrist, {wide:.3f} m wide, {k.sum()} points kept", flush=True)
    A = np.linalg.inv(np.array(o.matrix_world))
    o.data.vertices.foreach_set("co", (P @ A[:3, :3].T + A[:3, 3]).astype(np.float32).ravel())
    b = bmesh.new()
    b.from_mesh(o.data)
    b.verts.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[b.verts[i] for i in np.flatnonzero(~keep)], context="VERTS")
    b.to_mesh(o.data)
    b.free()


def move(man, **how):
    for o, P, A in man:
        q = way(P, **how)
        q = (q @ A[:3, :3].T + A[:3, 3]).astype(np.float32).ravel()
        if o.type == "MESH":
            o.data.vertices.foreach_set("co", q)
            o.data.update()
        else:
            o.data.points.foreach_set("position", q)
            o.data.update_tag()


def camera(bpy, sk, c):
    a, e = math.radians(c["az"]), math.radians(c["el"])
    l = c["loc"]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(l, (l[0] + 10 * math.sin(a) * math.cos(e), l[1] + 10 * math.cos(a) * math.cos(e), l[2] + 10 * math.sin(e)), lens=c["lens"], focus="f_room", fstop=4.0)
    cam.data.shift_y, cam.data.clip_start, cam["stage_camera"] = c["shift"], 0.02, "landing"


def draw(bpy, m, names, res, spp, keep=None, box=None):
    lt = m.lt
    m.pose("landing", 0.0, "police")
    lt.use(names)
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.hide_render = not o.lightgroup or o.lightgroup not in names
    for n in ("line0", "line1", "line2", "sill_strip"):
        bpy.data.objects[n].hide_render = n not in names
    for n in ("front_door_blue", "blue_in"):
        bpy.data.objects[n].hide_render = True
    bpy.context.view_layer.update()
    lt.settings(spp, res, 0.03, 9, clamp=3.0)
    bpy.context.scene.cycles.diffuse_bounces = 5
    return lt.layers(res, keep=keep, box=box)


def beam(bpy, lamp, body):
    """A torch held at a slant before a door: the spot is brightest where it lies nearest to the lens and runs out to the far side, a
    weak light lies between lens and spot, and the rim of its glass shines past the black head, so that the thing in his hand is a torch."""
    import drive_night_geo as g
    from mathutils import Vector
    M = lamp.matrix_world
    at, d = M.translation.copy(), -M.col[2].xyz.normalized()
    watt, cone, col, r = lamp.data.energy, math.degrees(lamp.data.spot_size), tuple(lamp.data.color), lamp.data.shadow_soft_size
    door = (5.40 - at.y) / d.y                                                                      # how far along the beam the door is
    mid = at + d * door
    half = door * math.tan(math.radians(cone / 2)) / d.y                                            # half the spot's width on the door
    lamp.data.energy, lamp.data.spot_blend, lamp.data.spot_size = watt * 0.42, 1.0, math.radians(cone * 1.35)
    core = g.spot("torch_core", at, watt * 0.95, col, mid - Vector((half * 0.42, 0, 0)), cone * 0.95, 1.0, r)
    spill = g.spot("torch_spill", at, watt * 0.050, col, mid - Vector((half * 0.9, 0, 0.02)), 120, 1.0, r)
    V = np.array([(body.matrix_world @ v.co)[:] for v in body.data.vertices]) - np.array(at)
    u = V @ np.array(d)
    R = np.linalg.norm(V - u[:, None] * np.array(d)[None], axis=1)
    front = float(u[R < 0.06].max())
    wide = float(R[(u > front - 0.012) & (R < 0.06)].max())
    print(f"TORCH cone {cone:.0f}, door {door:.2f} m, lens front {front:.3f}, radius {wide:.3f}, body to {float(u[R < 0.06].min()):.3f}", flush=True)
    e1 = d.cross(Vector((0, 0, 1))).normalized()
    e2 = d.cross(e1)
    c = at + d * (front + 0.0005)
    a = np.linspace(0, 2 * math.pi, 40)
    mt = bpy.data.materials.new("torch rim")
    mt.use_nodes = True
    e = mt.node_tree.nodes["Principled BSDF"]
    e.inputs["Emission Color"].default_value, e.inputs["Emission Strength"].default_value = (*col, 1), 9.0
    ring = g.tube("torch_rim", np.array([(c + e1 * (wide + 0.0004) * math.cos(t) + e2 * (wide + 0.0004) * math.sin(t))[:] for t in a]), 0.0013, mt, res=2)
    return [core, spill, ring]


def blender(a):
    o = lambda k, d: a[a.index(k) + 1] if k in a else d                                            # noqa: E731
    pose = int(a[2]) if a[0] == "plate" else int(o("--pose", 0))
    bpy, sk, m, p, man = scene(pose)
    sc = bpy.context.scene
    sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("OMP_NUM_THREADS", 2))
    camera(bpy, sk, CAMS[pose])
    bpy.context.view_layer.update()
    if a[0] == "shape":
        return shape(bpy, man, a[1])
    res = tuple(int(v) for v in o("--res", "1280x720" if a[0] == "plate" else "640x360").split("x"))
    spp = int(o("--spp", 24 if a[0] == "plate" else 12))
    if a[0] == "torch":                                                                             # 2.28a: the light of the torch in his hand alone, over the first picture
        os.environ["LAYERS_DIR"] = os.path.abspath(a[1])
        p.torch(float(o("--watts", 25)))
        T = [q for q in p.objects if "torch" in q.name and q.type in ("LIGHT", "MESH")]
        T += beam(bpy, next(q for q in T if q.type == "LIGHT"), next(q for q in T if q.type == "MESH"))
        m.lt.group("torch", *T)
        L = draw(bpy, m, ("torch",), res, spp, keep="him_torch0" if res[0] == 1280 else "him_torch_small")
        print("OFFICER torch", {k: round(float(v.mean()), 5) for k, v in L.items()}, flush=True)
        return
    if a[0] in PART:                                                                                # a part of him alone, laid into both plates
        os.environ["LAYERS_DIR"] = os.path.abspath(a[1])
        for i in (0, 1):
            move(man, **POSES[i])
            camera(bpy, sk, CAMS[i])
            bands(bpy)
            draw(bpy, m, BASE, (1280, 720), 24, keep=f"him_{a[0]}_base{i}", box=PART[a[0]])
            bands(bpy, BACK)
            draw(bpy, m, m.SWEEP, (1280, 720), 24, keep=f"him_{a[0]}_blue{i}", box=PART[a[0]])
        print("OFFICER", a[0], flush=True)
        return
    if a[0] == "plate":
        os.environ["LAYERS_DIR"] = os.path.abspath(a[1])
        draw(bpy, m, BASE, res, spp, keep=f"him_base{pose}")
        bands(bpy, BACK)
        draw(bpy, m, m.SWEEP, res, spp, keep=f"him_blue{pose}")
        print("OFFICER plate", pose, flush=True)
        return
    box = tuple(float(v) for v in o("--box", "0.2,0,0.72,1").split(","))
    if "--base" in a:                                                                              # the base light of an earlier look, only the blue anew
        L = {k: v for k, v in np.load(o("--base", "")).items() if not k.startswith("sweep")}
    else:
        L = draw(bpy, m, BASE, res, spp, box=box)
        m.lt.develop(L, dict(MIX), a[1].replace(".png", "_dark.png"), 0.0)
    bands(bpy, BACK)
    L.update(draw(bpy, m, ("sweepa1", "sweepa3", "sweepa5", "sweepb3"), res, max(spp // 2, 4), box=box))
    np.savez(a[1].replace(".png", ".npz"), **L)
    m.lt.develop(L, dict(MIX, sweepa1=0.3, sweepa5=0.3, sweepb3=0.1), a[1], 0.0)
    print("OFFICER look", a[1], flush=True)


def shape(bpy, man, folder):
    """Everything as triangles in the world: the place, and him at rest (his hair as ribbons turned to the camera)."""
    dg = bpy.context.evaluated_depsgraph_get()
    mine, V, T, k, kinds = {o.name for o, _, _ in man}, [], [], 0, {}
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE", "SURFACE") or o.hide_render or o.name in mine or not o.visible_camera or o.name in ("front_door_blue", "sill_strip"):
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        me.calc_loop_triangles()
        v, t = np.empty(3 * len(me.vertices), np.float32), np.empty(3 * len(me.loop_triangles), np.int32)
        me.vertices.foreach_get("co", v)
        me.loop_triangles.foreach_get("vertices", t)
        A = np.array(o.matrix_world)
        v = v.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]
        if o.name in ("line0", "line1", "line2"):                                                   # down to the carpet: no hair of darkness under the light
            v[v[:, 2] < UP + 0.005, 2] = UP + 0.0004
        V.append(v)
        kinds[o.type] = kinds.get(o.type, 0) + 1
        T.append(t.reshape(-1, 3) + k)
        k += len(V[-1])
        e.to_mesh_clear()
    V, T, MV, MT, MK, k = np.concatenate(V).astype(np.float32), np.concatenate(T), [], [], [], 0
    eye = np.array(CAMS[0]["loc"])
    for o, _, _ in man:
        if o.type == "MESH":
            P = points(o)
            o.data.calc_loop_triangles()
            t = np.empty(3 * len(o.data.loop_triangles), np.int32)
            o.data.loop_triangles.foreach_get("vertices", t)
            t = t.reshape(-1, 3)
        else:
            if "Vellus" in o.name:
                continue
            q = np.empty(3 * len(o.data.points), np.float32)
            o.data.points.foreach_get("position", q)
            A = np.array(o.matrix_world)
            q = q.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]
            n = len(o.data.curves[0].points)
            c = q.reshape(-1, n, 3)[::2, np.linspace(0, n - 1, 9).astype(int)]                       # enough for an outline
            n = 9
            d = np.gradient(c, axis=1)
            w = np.cross(d, c - eye)
            w *= 0.0014 / np.maximum(np.linalg.norm(w, axis=-1, keepdims=True), 1e-9)
            P = np.stack([c - w, c + w], 2).reshape(-1, 3)
            i = (np.arange(len(c))[:, None] * n + np.arange(n - 1)[None]).ravel() * 2
            t = np.concatenate([np.stack([i, i + 1, i + 3], 1), np.stack([i, i + 3, i + 2], 1)])
            print(f"  hair: {len(c)} strands of {n} points", flush=True)
        print(f"  {o.name}: {len(P)} points", flush=True)
        MV.append(P)
        MT.append(t + k)
        MK.append(np.full(len(t), 1 if "_tape_" in o.name else 2 if "torch" in o.name else 3 if "body" in o.name else 0, np.uint8))      # silver, torch, skin: for the grey picture
        k += len(P)
    os.makedirs(folder, exist_ok=True)
    np.savez(os.path.join(folder, "him_shape.npz"), V=V, T=T, MV=np.concatenate(MV).astype(np.float32), MT=np.concatenate(MT), MK=np.concatenate(MK))
    print("  things of the place:", kinds, "left out:", sorted({o.type for o in bpy.data.objects} - set(kinds)), flush=True)
    print(f"OFFICER shape: place {len(T)}, man {sum(map(len, MT))} triangles", flush=True)


if __name__ == "__main__" and "--" in sys.argv:
    blender(sys.argv[sys.argv.index("--") + 1:])
elif __name__ == "__main__":
    import shared_hall_officer_film as film
    film.main(sys.argv[1:])
