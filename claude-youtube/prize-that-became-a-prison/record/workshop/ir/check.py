"""Build the inspection room (no render) and check grounding, clearances and the people's hands."""
import os
import sys
import time

ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(ROOT, "..", "..", "noir-kit"))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "stages"))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import setkit as sk  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
withcast = "--nocast" not in args
t0 = time.time()
sk.reset()
import inspection_room as ir  # noqa: E402

ir.build(cast=withcast)
print(f"CHECK build {time.time() - t0:.1f} s; objects {len(bpy.data.objects)}")
dg = bpy.context.evaluated_depsgraph_get()


def tree_of(objs):
    verts, polys = [], []
    for o in objs:
        if o.type not in ("MESH", "CURVE") or o.hide_render:
            continue
        ev = o.evaluated_get(dg)
        try:
            me = ev.to_mesh()
        except RuntimeError:
            continue
        if me is None:
            continue
        mw = o.matrix_world
        b = len(verts)
        verts.extend(mw @ v.co for v in me.vertices)
        polys.extend([b + i for i in p.vertices] for p in me.polygons)
        ev.to_mesh_clear()
    if not polys:
        return None, []
    return BVHTree.FromPolygons(verts, polys), verts


def desc(h):
    return [h] + list(h.children_recursive)


def report(label, ta, tb):
    if ta is None or tb is None:
        print(f"CHECK {label}: n/a")
        return
    ov = ta.overlap(tb)
    print(f"CHECK {label}: {len(ov)} intersecting face pairs")


bench = [o for o in bpy.data.objects if o.name.startswith("bench_")]
tb, _ = tree_of(bench)
for beat in ("ch00", "ch05"):
    ir.set_beat(beat)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    trees = {}
    for n, h in ir._STATE["props"].items():
        if h.hide_render:
            continue
        t, vs = tree_of([o for o in desc(h) if "tag" not in o.name and "twine" not in o.name])
        trees[n] = (t, vs)
        lo = min(v.z for v in vs)
        print(f"CHECK {beat} {n}: z {lo:.4f}..{max(v.z for v in vs):.3f}  x {min(v.x for v in vs):.3f}..{max(v.x for v in vs):.3f}  "
              f"y {min(v.y for v in vs):.3f}..{max(v.y for v in vs):.3f}")
    names = list(trees)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            report(f"{beat} {names[i]} x {names[j]}", trees[names[i]][0], trees[names[j]][0])
    if beat == "ch00":
        tag_t, tag_v = tree_of([bpy.data.objects["luggage_tag"]])
        case_t = trees["dawn-suitcase"][0]
        report("tag x suitcase", tag_t, case_t)
        ds = [case_t.find_nearest(v)[3] for v in tag_v]
        print(f"CHECK tag gap to case: min {min(ds) * 1000:.2f} mm, max {max(ds) * 1000:.2f} mm")
        tw_t, tw_v = tree_of([bpy.data.objects["luggage_tag_twine"]])
        report("twine x suitcase", tw_t, case_t)
        ds = [case_t.find_nearest(v)[3] for v in tw_v]
        print(f"CHECK twine gap to case: min {min(ds) * 1000:.2f} mm, max {max(ds) * 1000:.2f} mm")
        people = {}
        if withcast:
            for nm in ("Dawn", "OfficerA", "OfficerB"):
                h = bpy.data.objects[nm]
                t, vs = tree_of(desc(h))
                people[nm] = t
                loose = [o.name for o in bpy.data.objects if o.name.startswith(nm) and o not in desc(h)]
                print(f"CHECK {nm}: feet z {min(v.z for v in vs):.4f}, top {max(v.z for v in vs):.3f}, "
                      f"y {min(v.y for v in vs):.3f}..{max(v.y for v in vs):.3f}; not under holder: {loose}")
                report(f"{nm} x bench", t, tb)
                for n2, (t2, _) in trees.items():
                    report(f"{nm} x {n2}", t, t2)
                rig = bpy.data.objects[h["rig"]]
                for k in ("L", "R"):
                    pb = rig.pose.bones[f"hand_fk.{k}"]
                    print(f"CHECK {nm} hand.{k} wrist {tuple(round(c, 3) for c in rig.matrix_world @ pb.head)} "
                          f"tip {tuple(round(c, 3) for c in rig.matrix_world @ pb.tail)}")
            report("Dawn x OfficerA", people["Dawn"], people["OfficerA"])
            report("OfficerA x OfficerB", people["OfficerA"], people["OfficerB"])
sc = bpy.data.objects["xray-scanner"]
st_t, _ = tree_of(desc(sc))
bt, bv = tree_of([bpy.data.objects["belt_tray"]])
report("belt tray x scanner", bt, st_t)
print(f"CHECK belt tray z {min(v.z for v in bv):.4f}")
for nm in ("scanner_blank_plate", "scanner_screen"):
    t2, _ = tree_of([bpy.data.objects[nm]])
    report(f"{nm} x scanner", t2, st_t)
print(f"CHECK done {time.time() - t0:.1f} s")
