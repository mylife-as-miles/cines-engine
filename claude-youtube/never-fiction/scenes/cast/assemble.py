"""Put one person together in Blender: body, skin, eyes, hair and shoes as Beyond Engine wrote them (its Blender package),
and the clothes we cut and draped in place of the editor's own.

    $BPY -I assemble.py -- <character> <pose> [--wear trousers,top,coat,scarf] [--as name] [--hair settled.npz]

Writes $CAST_OUT/<character>-<name or pose>.blend with everything under one empty called "Cast <character>", standing on
z = 0 and facing -y. It holds Epic-derived geometry: it stays outside Git. Nobody is ever saved without clothes: if a part
of the outfit in cast_spec.json is missing, this stops.
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402  (first)
import numpy as np  # noqa: E402

from cloth_body import folder_of, garment_of, put  # noqa: E402
from layers import called, left_out  # noqa: E402

OUT = os.environ.get("CAST_OUT", "/home/user/cast/out")
SPEC = json.load(open(os.path.join(HERE, "cast_spec.json")))["characters"]


def kit(folder):
    """The package's own setup.py, as a module."""
    s = importlib.util.spec_from_file_location("beyond_kit", os.path.join(folder, "setup.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def label(o):
    return o.name.split(".")[0]


def material_names(o):
    return {m.name.split(".")[0] for m in o.data.materials if m}


def islands(bm):
    """The connected pieces of a mesh: lists of faces."""
    seen, out = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        seen.add(f.index)
        one, todo = [], [f]
        while todo:
            a = todo.pop()
            one.append(a)
            for v in a.verts:
                for b in v.link_faces:
                    if b.index not in seen:
                        seen.add(b.index)
                        todo.append(b)
        out.append(one)
    return out


def scraps(before, bm, area=6e-4, few=30):
    """What a cut has left over: small pieces that were part of something larger, and now hang in the air by themselves.
    before: {corner's number: faces of the piece it was in}."""
    return [f for one in islands(bm) if (len(one) < few or sum(f.calc_area() for f in one) < area) and len(one) < 0.5 * before[one[0].verts[0].index] for f in one]


def prune(o, hide):
    """Leave out the faces whose every corner is marked, and the scraps that this leaves."""
    import bmesh
    me = o.data
    assert len(hide) == len(me.vertices), (o.name, len(hide), len(me.vertices))
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bm.faces.index_update()
    before = {v.index: len(one) for one in islands(bm) for f in one for v in f.verts}
    gone = [f for f in bm.faces if all(hide[v.index] for v in f.verts)]
    bmesh.ops.delete(bm, geom=gone, context="FACES_ONLY")
    bm.faces.index_update()
    left = scraps(before, bm)
    if left:
        print(f"SCRAPS {o.name}: {len(left)} faces left hanging by the cut taken away")
        bmesh.ops.delete(bm, geom=left, context="FACES_ONLY")
    bm.to_mesh(me)
    bm.free()


def rehair(o, d):
    """Put the hairs that settle_hair.py laid over the clothes in place of the ones the editor styled over its own."""
    P, r, c = d["P"].astype(np.float64), d["radius"].astype(np.float32), d["colour"].astype(np.float64)
    M = np.linalg.inv(np.array(o.matrix_world))                     # the hairs hang on the head, which may have moved
    P = (P @ M[:3, :3].T + M[:3, 3]).astype(np.float32)
    n, s = P.shape[:2]
    m = o.data.materials[0]
    light = np.clip((float(c.reshape(-1, 3).mean(0) @ (0.2126, 0.7152, 0.0722)) - 0.02) / 0.10, 0, 1)      # as setup.py does
    light = light * light * (3 - 2 * light)
    tint = np.ones((n * s, 4), np.float32)
    tint[:, :3] = (1 - (1 - c) ** (1 + 1.4 * light)).reshape(-1, 3)
    data = bpy.data.hair_curves.new(o.data.name)
    data.add_curves([s] * n)
    data.position_data.foreach_set("vector", P.ravel())
    data.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", r.ravel())
    data.attributes.new("strand_color", "FLOAT_COLOR", "POINT").data.foreach_set("color", tint.ravel())
    data.materials.append(m)
    o.data = data


def drape(o, X):
    """Give a garment of the editor's the places the solver found for its points, in world axes, in place of its rig's."""
    me = o.data
    assert len(X) == len(me.vertices), (o.name, len(X), len(me.vertices))
    for m in [m for m in o.modifiers if m.type == "ARMATURE"]:
        o.modifiers.remove(m)
    M = np.linalg.inv(np.array(o.matrix_world))
    me.vertices.foreach_set("co", (X @ M[:3, :3].T + M[:3, 3]).astype(np.float32).ravel())
    me.update()


def freeze(objs):
    """What finds its place on the skin by the number of a point (the wet edges of the eyes, the down on the skin) keeps the place it
    has now: once the skin under the clothes is left out, those numbers mean something else."""
    dg = bpy.context.evaluated_depsgraph_get()
    todo = [o for o in objs if any(m.type == "NODES" for m in o.modifiers)]
    for o in todo:
        e = o.evaluated_get(dg)
        if o.type == "MESH":
            me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg)
            o.modifiers.clear()
            o.data = me
        else:
            P = np.empty(3 * len(e.data.points), np.float32)
            e.data.points.foreach_get("position", P)
            assert len(P) == 3 * len(o.data.points), o.name
            o.modifiers.clear()
            o.data.points.foreach_set("position", P)
            o.data.update_tag()
    return [o.name for o in todo]


def dressed(cid, wear, garments):
    """Everything cast_spec.json puts on this person is there, from the editor or from us. Otherwise nothing is saved."""
    here = set().union(*(called(g) for g in garments)) if garments else set()
    for it in SPEC[cid]["record"]["outfit"]:
        k = it if isinstance(it, str) else it["id"]
        if k not in here and not left_out({"id": k}, wear):
            raise SystemExit(f"{cid} would stand there without {k}: nothing is built. The package holds {sorted(map(str, here))}")


def person(cid, pose, wear=(), hair=None, name=None):
    """Build the package in the open scene. Returns (holder, body, {what: object}). name: which finished outfit it is."""
    folder, bend = folder_of(cid, pose)
    was = set(bpy.data.objects)
    added = kit(folder).build(folder, lights=False)
    new = [o for o in bpy.data.objects if o not in was]
    body = next(o for o in new if o.type == "MESH" and "Character surface" in material_names(o))
    for o in [o for o in new if o.type == "MESH" and o.parent is None]:       # the importer's bone shapes
        new.remove(o)
        bpy.data.objects.remove(o, do_unlink=True)
    mine = os.path.join(OUT, "cloth", f"{cid}-{name or pose}-parts.npz")
    d = np.load(mine) if wear else None
    made = {p["name"].split("_")[0] for p in json.loads(str(d["index"]))} if wear else set()
    if os.path.exists(mine.replace("-parts", "-scarf-parts")):
        made.add("scarf")
    if set(wear) - made:
        raise SystemExit(f"{cid} {pose}: finish.py has not made {sorted(set(wear) - made)}")
    worn = np.load(os.path.join(OUT, "cloth", f"{cid}-{pose}-worn.npz")) if wear else None
    index = json.loads(str(worn["index"])) if wear else []
    kept = []
    for o in list(new):
        g = garment_of(o) if o.type == "MESH" else None
        if g is None:
            continue
        if left_out(g, wear):
            new.remove(o)
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        kept.append(g)
        i = next((i for i, q in enumerate(index) if q["mesh"] == o.name.replace(" ", "_")), None)
        if i is not None and index[i].get("draped"):
            drape(o, worn[f"{i}:P"].astype(float))
        if i is not None and f"hide_{i}" in d.files:
            prune(o, d[f"hide_{i}"])
    dressed(cid, wear, kept)
    if bend:
        put(cid, pose, next(o for o in new if o.type == "ARMATURE"))
    holder = bpy.data.objects.new(f"Cast {cid}", None)
    bpy.context.scene.collection.objects.link(holder)
    for o in new:
        if o.parent is None:
            o.parent = holder
    bpy.context.view_layer.update()
    freeze(new)
    if hair is not None:
        rehair(next(o for o in new if o.type == "CURVES" and label(o) == "Hair strands"), np.load(hair))
    del added
    holder["pose"] = pose
    if SPEC[cid]["poses"].get(pose, {}).get("feet_off"):           # feet that hang, or stand on a stool's ring: the seat gives the height
        return holder, body, {label(o): o for o in new}
    from look import bounds
    low = float(bounds([o for o in new if o.type == "MESH" and (garment_of(o) or o is body)])[0][2])
    holder["raised"] = -low                                        # dress.py raises what it adds by as much
    for o in new:                                                  # its shoes stand on z = 0
        if o.parent is holder:
            o.location.z -= low
    bpy.context.view_layer.update()
    return holder, body, {label(o): o for o in new}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cid")
    ap.add_argument("pose")
    ap.add_argument("--wear", default="")
    ap.add_argument("--as", dest="name", default=None)
    ap.add_argument("--hair", default=None)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wear = [w for w in a.wear.split(",") if w]
    holder, body, parts = person(a.cid, a.pose, wear, a.hair, a.name)
    import dress
    objs = dress.dress(a.cid, a.pose, holder, body, wear, a.name) if wear else []
    spec = SPEC[a.cid]["poses"].get(a.pose, {})
    if spec.get("holds") or spec.get("dressing"):
        import things
        objs += things.give(a.cid, a.pose, spec, holder, next(o for o in holder.children_recursive if o.type == "ARMATURE"), body)
    keep = SPEC[a.cid].get("blender", {}).get("palms")
    if keep:
        import palms
        palms.soften(body, a.cid, keep)
    import whole
    bpy.context.view_layer.update()
    whole.stop_if_not(holder, strict=True)
    print("PARTS", sorted(parts), "+", [o.name for o in objs])
    path = os.path.join(OUT, f"{a.cid}-{a.name or a.pose}.blend")
    bpy.context.preferences.filepaths.save_version = 0              # no .blend1 beside it
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    print("SAVED", path)
