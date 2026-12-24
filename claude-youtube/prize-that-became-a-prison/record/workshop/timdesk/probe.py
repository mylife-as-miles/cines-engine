"""Probe the props and Tim's rig (no render). Takes the machine-wide render lock so no two Blender processes run."""
import fcntl
import os
import sys
import time

ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, os.path.join(ROOT, "..", "noir-kit"))
sys.path.insert(0, os.path.join(ROOT, "scenes"))
sys.path.insert(0, os.path.join(ROOT, "scenes", "stages"))
t0 = time.time()
lock = open("/tmp/cines_render.lock", "w")
print("PROBE waiting for the lock", flush=True)
fcntl.flock(lock, fcntl.LOCK_EX)
print(f"PROBE lock after {time.time() - t0:.0f} s", flush=True)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import props  # noqa: E402
import setkit as sk  # noqa: E402

sk.reset()


def bbox(h):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in h.children_recursive if o.type == "MESH" for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


def slices(h, axis_z_list, label):
    tree = props.surface_bvh(h)
    for z in axis_z_list:
        row = []
        for d, name in (((1, 0, 0), "+x"), ((-1, 0, 0), "-x"), ((0, 1, 0), "+y"), ((0, -1, 0), "-y")):
            o = Vector((-d[0] * 2, -d[1] * 2, z))
            r = tree.ray_cast(o, Vector(d))
            row.append(f"{name} {'none' if r[0] is None else round((r[0].x if d[0] else r[0].y), 3)}")
        print(f"PROBE {label} z={z:.2f}: first hit coming from each side: {row}", flush=True)


for name, size, axis in (("desk-lamp", 0.55, "z"), ("laptop", 0.36, "long"), ("dining-chair", 0.95, "z"),
                         ("file-folders", 0.34, "long"), ("visitor-chair", 0.82, "z"), ("judge-chair", 1.25, "z")):
    h = props.load(name, size=size, axis=axis, loc=(0, 0, 0), turn_deg=0)
    lo, hi = bbox(h)
    n = [o for o in h.children_recursive if o.type == "MESH"]
    print(f"PROBE {name}: dims {tuple(round(v, 3) for v in (hi - lo))} lo {tuple(round(v, 3) for v in lo)} hi {tuple(round(v, 3) for v in hi)}; "
          f"{len(n)} meshes, {sum(len(o.data.polygons) for o in n)} faces, mats {[s.material.name for o in n for s in o.material_slots]}", flush=True)
    if name in ("dining-chair", "visitor-chair", "judge-chair"):
        tree = props.surface_bvh(h)
        for x in (-0.2, -0.1, 0.0, 0.1, 0.2):
            r = tree.ray_cast(Vector((x, 0.0, 2.0)), Vector((0, 0, -1)))
            print(f"PROBE {name} top at x={x:+.2f}, y=0: z {None if r[0] is None else round(r[0].z, 3)}", flush=True)
        for y in (-0.2, -0.1, 0.1, 0.2):
            r = tree.ray_cast(Vector((0.0, y, 2.0)), Vector((0, 0, -1)))
            print(f"PROBE {name} top at x=0, y={y:+.2f}: z {None if r[0] is None else round(r[0].z, 3)}", flush=True)
        slices(h, (0.2, 0.45, 0.6, 0.8), name)
    if name == "desk-lamp":
        slices(h, (0.01, 0.03, 0.1, 0.25, 0.35, 0.41, 0.45, 0.5), name)
        tree = props.surface_bvh(h)
        for y in (-0.1, -0.05, 0.0, 0.05, 0.1, 0.15, 0.2):
            r = tree.ray_cast(Vector((0.0, y, 2.0)), Vector((0, 0, -1)))
            r2 = tree.ray_cast(Vector((0.0, y, -1.0)), Vector((0, 0, 1)))
            print(f"PROBE lamp at y={y:+.2f}: top z {None if r[0] is None else round(r[0].z, 3)}, underside z {None if r2[0] is None else round(r2[0].z, 3)}", flush=True)
        # the shade's rim: rays from the bulb in the y-z plane
        B = Vector((0.0, 0.072, 0.408))
        import math
        for deg in range(-90, 100, 10):
            a = math.radians(deg)
            d = Vector((0.0, math.cos(a), math.sin(a)))
            r = tree.ray_cast(B, d, 1.0)
            print(f"PROBE lamp bulb ray yz {deg:+d} deg: {'free' if r[0] is None else round(r[3], 3)}", flush=True)
        for deg in range(-90, 100, 15):
            a = math.radians(deg)
            d = Vector((math.sin(a) * 0.72, 0.68 * math.cos(a), -0.73 * math.cos(a))).normalized()
            d = (Vector((0.0, 0.68, -0.73)).normalized() * math.cos(a) + Vector((1, 0, 0)) * math.sin(a)).normalized()
            r = tree.ray_cast(B, d, 1.0)
            print(f"PROBE lamp bulb ray off-axis toward +x {deg:+d} deg: {'free' if r[0] is None else round(r[3], 3)}", flush=True)
    if name == "laptop":
        slices(h, (0.005, 0.012, 0.02, 0.05, 0.1, 0.15, 0.2), name)
    for o in [h] + list(h.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)

import people  # noqa: E402
import rigged  # noqa: E402

t1 = time.time()
tim = people.man("Tim", age=0.58, tone=(0.09, 0.095, 0.11))
print(f"PROBE Tim built in {time.time() - t1:.1f} s", flush=True)
rig = rigged.rig_of(tim)
pb = rig.pose.bones
mw = rig.matrix_world
names = sorted(b.name for b in pb if ("thumb" in b.name or "f_index" in b.name or "palm" in b.name) and b.name.endswith(".R"))
print("PROBE finger bones (R):", names, flush=True)
print("PROBE arm/hand bones:", sorted(b.name for b in pb if ("hand" in b.name or "forearm" in b.name or "upper_arm" in b.name) and b.name.endswith(".R")), flush=True)
for n in ("upper_arm_fk.R", "forearm_fk.R", "hand_fk.R", "thigh_fk.R", "shin_fk.R", "foot_fk.R", "DEF-spine.006", "DEF-f_index.01.R",
          "DEF-f_index.02.R", "DEF-f_index.03.R", "DEF-thumb.01.R", "DEF-thumb.02.R", "DEF-thumb.03.R", "DEF-f_pinky.01.R", "DEF-f_middle.01.R",
          "DEF-f_middle.03.R", "DEF-hand.R"):
    if n in pb:
        b = pb[n]
        print(f"PROBE bone {n}: head {tuple(round(v, 3) for v in mw @ b.head)} tail {tuple(round(v, 3) for v in mw @ b.tail)} len {b.length:.3f}", flush=True)
for o in tim.children_recursive:
    if o.type == "MESH":
        bpy.context.view_layer.update()
        print(f"PROBE Tim mesh {o.name}: {len(o.data.vertices)} verts, mods {[m.type for m in o.modifiers]}, mats {[s.material.name if s.material else None for s in o.material_slots]}", flush=True)
suit = bpy.data.objects.get("Tim_male_casualsuit05")
if suit is not None:
    me = suit.data
    adj = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        adj[a].append(b)
        adj[b].append(a)
    seen = [False] * len(me.vertices)
    for v0 in range(len(me.vertices)):
        if seen[v0]:
            continue
        comp, stack = [], [v0]
        seen[v0] = True
        while stack:
            v = stack.pop()
            comp.append(v)
            for w in adj[v]:
                if not seen[w]:
                    seen[w] = True
                    stack.append(w)
        cs = [suit.matrix_world @ me.vertices[i].co for i in comp]
        print(f"PROBE suit part: {len(comp)} verts, x {min(c.x for c in cs):+.3f}..{max(c.x for c in cs):+.3f}, y {min(c.y for c in cs):+.3f}..{max(c.y for c in cs):+.3f}, "
              f"z {min(c.z for c in cs):.3f}..{max(c.z for c in cs):.3f}", flush=True)
print(f"PROBE done in {time.time() - t0:.0f} s", flush=True)
