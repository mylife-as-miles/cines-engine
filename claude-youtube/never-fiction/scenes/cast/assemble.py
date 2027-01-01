"""Put one person together in Blender: body, skin, eyes, hair and shoes as Beyond Engine wrote them (its Blender package),
and the clothes we cut and draped in place of the editor's own.

    $BPY -I assemble.py -- <character> <pose> [--wear trousers,top,coat] [--as name]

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

OUT = os.environ.get("CAST_OUT", "/home/user/cast/out")
SPEC = json.load(open(os.path.join(HERE, "cast_spec.json")))["characters"]
# what each of our garments takes the place of in the editor's package
REPLACES = {"trousers": ("oxfordTrousers", "cargo", "berryFlares", "paddockFlares"), "top": ("knitCrew", "longTee", "tourTee"),
            "coat": ("oxfordCoat",), "shirt": ("checkShirt",), "jacket": ("motoJacket",)}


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


NOT_CLOTHES = {"Character surface", "Eyebrows", "Lashes", "Fitted cards", "Baked hair cards", "Hairline and crown", "Fine hairline",
               "Cornea and iris", "Hair strands", "Facial hair strands", "Peach fuzz strands", "Vellus hair strands"}


def person(cid, pose, wear=(), hair=None):
    """Build the package in the open scene. Returns (holder, body, {what: object})."""
    folder = os.path.join(OUT, "pkg", f"{cid}-{pose}")
    was = set(bpy.data.objects)
    added = kit(folder).build(folder, lights=False)
    new = [o for o in bpy.data.objects if o not in was]
    body = next(o for o in new if o.type == "MESH" and "Character surface" in material_names(o))
    for o in [o for o in new if o.type == "MESH" and o.parent is None]:       # the importer's bone shapes
        new.remove(o)
        bpy.data.objects.remove(o, do_unlink=True)
    names = json.load(open(os.path.join(folder, "garments.json"))) if os.path.exists(os.path.join(folder, "garments.json")) else {}
    gone = {n for w in wear for n in REPLACES.get(w, ())}
    for o in list(new):
        if o.type != "MESH":
            continue
        g = o.get("preset") or names.get(label(o))
        if g in gone:
            new.remove(o)
            bpy.data.objects.remove(o, do_unlink=True)
    holder = bpy.data.objects.new(f"Cast {cid}", None)
    bpy.context.scene.collection.objects.link(holder)
    for o in new:
        if o.parent is None:
            o.parent = holder
    bpy.context.view_layer.update()
    strands = next((o for o in new if o.type == "CURVES" and label(o) == "Hair strands"), None)
    if hair is not None and strands is not None:                   # the same hairs, settled over the clothes
        P = np.load(hair)["P"].astype(np.float32)
        assert P.size == 3 * len(strands.data.points), (P.shape, len(strands.data.points))
        strands.data.position_data.foreach_set("vector", P.ravel())
    del added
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
    holder, body, parts = person(a.cid, a.pose, wear, a.hair)
    import dress
    objs = dress.dress(a.cid, a.pose, holder, body, wear) if wear else []
    print("PARTS", sorted(parts), "+", [o.name for o in objs])
    path = os.path.join(OUT, f"{a.cid}-{a.name or a.pose}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    print("SAVED", path)
