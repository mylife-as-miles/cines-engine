"""Finish one cast member in Blender: the editor's rigged body, posed, dressed in its draped clothes and shoes, with the
props of the pose, soles on z = 0, and its hair last. Saves a .blend and a static, posed .glb.

    $BPY -I assemble.py -- <character> <pose> [--no-hair] [--no-save]

Reads $CAST_OUT/editor/*.glb (the bodies) and $CAST_OUT/cloth/<character>-<pose>-parts.npz (finish.py's clothes) and
writes $CAST_OUT/<character>-<pose>.blend and -posed.glb. All of these hold Epic-derived geometry: they stay outside
Git.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import beyond_rig as br  # noqa: E402

SPEC = json.load(open(os.path.join(HERE, "cast_spec.json")))["characters"]
OUT = os.environ.get("CAST_OUT", "/home/user/BeyondEngine/Projects/521-cast")
KEEP = ("Fitted_body", "Right_eye", "Left_eye", "Individual_brow_hairs", "Articulated_lashes", "Teeth",
        "Baked_hair_cards")


def load(cid, pose):
    preset = SPEC[cid]["poses"][pose]
    holder, arm, meshes = br.load(os.path.join(OUT, "editor", f"{cid}-{preset}.glb"), cid)
    for o in list(meshes):
        if not any(o.name.endswith("_" + k) for k in KEEP):
            bpy.data.objects.remove(o, do_unlink=True)
    return holder, arm, bpy.data.objects[cid + "_Fitted_body"]


def props_to_floor(z=0.0):
    """Shoes lift the figure and its props by a sole; stretch the furniture's legs and door posts down to the floor."""
    for o in bpy.data.objects:
        if not o.get("cast_prop") or o.type != "MESH" or not any(k in o.name for k in ("_leg", "jamb")):
            continue
        W, Wi = o.matrix_world, o.matrix_world.inverted()
        P = [W @ v.co for v in o.data.vertices]
        lo, hi = min(p.z for p in P), max(p.z for p in P)
        for v, p in zip(o.data.vertices, P):
            v.co = Wi @ Vector((p.x, p.y, hi + (p.z - hi) * (hi - z) / (hi - lo)))


def press_body(arm, body):
    """Sitting on the floor: the skin of the seat pressed flat, as the clothes were draped on it (cloth_body.frames).
    Kept as a shape key, so the rig still moves the body."""
    import numpy as np

    import poses
    from cloth_body import bone_worlds, raw_mesh
    P = np.array([p[:] for p in br.eval_points(body)])
    pel = br.bone_head(arm, "pelvis")
    d = poses.press_seat(P, pel, poses.floor_under(P, pel)) - P
    rows = np.flatnonzero(np.linalg.norm(d, axis=1) > 1e-5)
    _, _, names, W = raw_mesh(body)
    now, _ = bone_worlds(arm)
    A = np.zeros((len(P), 3, 3))
    for i, n in enumerate(names):
        if n in now:
            A += W[:, i, None, None] * np.array(now[n] @ (arm.matrix_world @ arm.data.bones[n].matrix_local).inverted())[:3, :3]
    v = np.linalg.solve(A[rows], d[rows][..., None])[..., 0] @ np.linalg.inv(np.array(body.matrix_world.to_3x3())).T
    if body.data.shape_keys is None:
        body.shape_key_add(name="Basis", from_mix=False)
    k = body.shape_key_add(name="seat on the floor", from_mix=False)
    for r, q in zip(rows.tolist(), v.tolist()):
        k.data[r].co = k.data[r].co + Vector(q)
    k.value = 1.0
    bpy.context.view_layer.update()
    Q = np.array([p[:] for p in br.eval_points(body)])
    print("SEAT pressed", len(rows), "points by up to", round(float(np.linalg.norm(d, axis=1).max()) * 1000, 1), "mm; off by", round(float(np.abs(Q - P - d).max()) * 1000, 2), "mm")


def save(cid, pose):
    """The posed, dressed character as a .blend (rig kept), and as a static GLB with the pose applied (meshes and
    the phone it holds)."""
    path = os.path.join(OUT, f"{cid}-{pose}.blend")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    glb = os.path.join(OUT, f"{cid}-{pose}-posed.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        if o.type == "MESH" and (o.name.startswith(cid) or (o.get("cast_prop") and "phone" in o.name)):
            o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_apply=True, export_skins=False,
                              export_animations=False, export_morph=False)
    return path + " " + glb


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cid, pose = argv[0], argv[1]
    import dress
    import poses
    bpy.ops.wm.read_factory_settings(use_empty=True)
    holder, arm, body = load(cid, pose)
    poses.apply(cid, pose, holder, arm, type("Body", (), {"obj": body}), [])
    bpy.context.view_layer.update()
    if "floor" in pose:
        press_body(arm, body)
    clothes = dress.dress(cid, pose, holder, body)               # draped on exactly this pose, in world space
    br.ground(holder, clothes + ([body] if not any("shoes" in o.name for o in clothes) else []))
    props_to_floor()
    holder["cast_id"], holder["cast_pose"] = cid, pose
    top = max(p.z for p in br.eval_points(body))
    print("STATURE", cid, pose, round(top, 4), "clothes", len(clothes), "triangles", sum(len(o.data.polygons) for o in clothes))
    if "--no-hair" not in argv:
        import hair
        print("HAIR", hair.attach_hair(cid, arm, body, "editor", pose=pose))
    if "--no-save" not in argv:
        print("SAVED", save(cid, pose))


if __name__ == "__main__":
    main()
