"""Finish one cast member in Blender: load the editor's rigged GLB, add the garments the editor lacks, men's short
hair, props held in the hands, pose on the rig, stand the soles on z = 0, and save a .blend.

    $BPY -I assemble.py -- <character> <pose> [--preview DIR] [--no-save]

Reads the GLBs from $CAST_OUT/editor (default /home/user/BeyondEngine/Projects/521-cast/editor) and writes
$CAST_OUT/<character>-<pose>.blend. Those files hold Epic-derived geometry: they stay outside Git.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import beyond_rig as br  # noqa: E402
import tailor as tl  # noqa: E402

SPEC = json.load(open(os.path.join(HERE, "cast_spec.json")))["characters"]
OUT = os.environ.get("CAST_OUT", "/home/user/BeyondEngine/Projects/521-cast")
KEEP = ("Fitted_body", "Right_eye", "Left_eye", "Individual_brow_hairs", "Articulated_lashes", "Teeth",
        "Baked_hair_cards")
EDITOR_NAMES = {"hoodie": "Washed_hoodie", "longTee": "Black_long_sleeve", "boots": "Lace-up_boots"}


def load(cid, pose):
    c = SPEC[cid]
    preset = c["poses"][pose]
    holder, arm, meshes = br.load(os.path.join(OUT, "editor", f"{cid}-{preset}.glb"), cid)
    keep = KEEP + tuple(EDITOR_NAMES[g["preset"]] for g in c["editor_garments"])
    for o in list(meshes):
        if not any(o.name.endswith("_" + k) for k in keep):
            bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(cid + "_")]
    body = bpy.data.objects[cid + "_Fitted_body"]
    return holder, arm, body


def dress(cid, body_obj, arm, seated=False):
    """The Blender garments for one character, from cast_spec.json's 'blender' entry."""
    c = SPEC[cid]
    b = c["blender"]
    body = tl.Body(body_obj, arm)
    obs = []
    j = body.j
    mat = lambda key, **kw: tl.fabric(f"{cid} {key}", b[key]["tone"], **kw)  # noqa: E731
    if "shoes" in b:
        obs += tl.shoes(body, f"{cid}_shoes", tl.fabric(f"{cid} shoes", b["shoes"]["tone"], rough=0.5, sheen=0.0),
                        kind=b["shoes"]["kind"])
    if "trousers" in b or "suit" in b or "uniform" in b:
        tone = b.get("trousers", b.get("suit", {})).get("tone")
        tmat = tl.fabric(f"{cid} trousers", tone)
        fit_kind = b.get("trousers", {}).get("fit", "suit")
        belt = tl.fabric(f"{cid} belt", b["belt"]["tone"], rough=0.45, sheen=0.0) if "belt" in b else None
        obs += tl.trousers(body, f"{cid}_trousers", tmat, ease=0.012,
                           straight=0.018 if fit_kind == "relaxed" else 0.015, hem_radius=0.064,
                           belt_material=belt)
    if "shirt" in b:
        sh = b["shirt"]
        smat = mat("shirt")
        tie_m = tl.fabric(f"{cid} tie", sh["tie"], rough=0.6, sheen=0.1) if "tie" in sh else None
        v = (float(j["spine_04"].z), 0.035) if sh.get("open_collar") else None
        collar = None if sh.get("blouse") else (0.03, 0.024)
        o, _ = tl.top(body, f"{cid}_shirt", smat, ease=0.004, collar=collar, v=v, tie_material=tie_m,
                      placket=(float(j["spine_01"].z), float(j["neck_01"].z)) if not sh.get("blouse") else None)
        obs += o
    if "top" in b:
        o, _ = tl.top(body, f"{cid}_top", mat("top", knit=True), ease=0.004, collar=None, neck_ease=0.02)
        obs += o
    if "uniform" in b:
        umat = mat("uniform")
        chest = float(j["spine_04"].z + 0.02)
        o, _ = tl.top(body, f"{cid}_uniform_shirt", umat, ease=0.005, collar=(0.032, 0.026),
                      v=(float(j["spine_05"].z + 0.01), 0.03),
                      placket=(float(j["spine_01"].z), float(j["neck_01"].z)), pockets=(chest, 0.085, 0.11, 0.12))
        obs += o
    if "suit" in b:
        su = b["suit"]
        jm = tl.fabric(f"{cid} jacket", su["tone"])
        w = 0.07 if su.get("womens") else 0.08
        obs += tl.jacket(body, f"{cid}_jacket", jm, ease=0.016, length=0.03 if su.get("womens") else 0.05,
                         v=(float(j["spine_02"].z - 0.01), w), seated=seated)
    if "cardigan" in b:
        cm = tl.fabric(f"{cid} cardigan", b["cardigan"]["tone"], knit=True, rough=0.9)
        obs += tl.jacket(body, f"{cid}_cardigan", cm, ease=0.012, length=-0.01, flare=0.02,
                         v=(float(j["spine_02"].z), 0.06), lapel=0.022, collar=0.0, open_below=0.045, seated=seated,
                         neck_ease=0.016)  # above the top at the nape
    if "coat" in b:
        km = tl.fabric(f"{cid} coat", b["coat"]["tone"], rough=0.88)
        knee = float((j["calf_l"].z + j["calf_r"].z) / 2)
        obs += tl.jacket(body, f"{cid}_coat", km, ease=0.024, length=body.crotch_z - knee + 0.02, flare=0.12,
                         v=(float(j["spine_04"].z + 0.02), 0.06), lapel=0.05, collar=0.05, seated=seated,
                         neck_ease=0.032)
    inner = [o for o in obs if re.search(r"_trousers", o.name)]
    outer = [o for o in obs if re.search(r"_(jacket|cardigan|coat)(?!.*(lining|button))", o.name)]
    if inner and outer and not os.environ.get("CAST_NO_CLEAR"):
        print("CLEAR", cid, tl.clear_over(body, outer, inner, z_min=float(j["spine_01"].z) - 0.09), "of", sum(len(o.data.vertices) for o in outer))
    return body, obs


def hide_toes(body_obj):
    """The toes always sit inside a shoe: mask them out of the body so a toe tip can never show through the shoe's
    rounded toe (the shoe is a coarse loft round the foot)."""
    toe = {g.index for g in body_obj.vertex_groups if "toe" in g.name.lower()}
    ids = [v.index for v in body_obj.data.vertices if any(g.group in toe and g.weight > 0.3 for g in v.groups)]
    if not ids:
        return 0
    vg = body_obj.vertex_groups.new(name="cast_hidden_toes")
    vg.add(ids, 1.0, "REPLACE")
    m = body_obj.modifiers.new("Hide toes inside the shoes", "MASK")
    m.vertex_group, m.invert_vertex_group = vg.name, True
    body_obj.modifiers.move(len(body_obj.modifiers) - 1, 0)
    return len(ids)


def save(cid, pose):
    """The posed, dressed character as a .blend (rig kept), and as a static GLB with the pose applied (meshes and
    the phone it holds; strand hair has no glTF form, so a curve-haired man's GLB carries only his scalp cap)."""
    path = os.path.join(OUT, f"{cid}-{pose}.blend")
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
    preview = argv[argv.index("--preview") + 1] if "--preview" in argv else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    holder, arm, body_obj = load(cid, pose)
    seated = SPEC[cid]["poses"][pose] == "sitting"
    body, garments = dress(cid, body_obj, arm, seated=seated)
    if any("_shoes" in g.name for g in garments):
        print("TOES hidden", hide_toes(body_obj))
    hair = SPEC[cid]["hair"]
    if hair["style"] == "men_short":
        import groom
        eyes = [bpy.data.objects[f"{cid}_{e}"] for e in ("Left_eye", "Right_eye")]
        centres = [e.matrix_world @ (sum((v.co for v in e.data.vertices), __import__("mathutils").Vector()) /
                                     len(e.data.vertices)) for e in eyes]
        groom.grow(body, arm, f"{cid}_hair_curves", centres, hair["length_mm"], hair["color"],
                   count=int(os.environ.get("CAST_HAIR_COUNT", "30000")))
    import poses  # noqa: E402
    props = poses.apply(cid, pose, holder, arm, body, garments)
    objs = [o for o in bpy.data.objects if o.type in ("MESH", "CURVES") and o.name.startswith(cid)]
    br.ground(holder, [o for o in objs if o.type == "MESH" and "hair" not in o.name.lower()])
    holder["cast_id"], holder["cast_pose"] = cid, pose
    print("STATURE", cid, pose, round(max(p.z for p in br.eval_points(body_obj)), 4),
          "floor", round(min(p.z for p in br.eval_points(body_obj)), 4))
    if preview:
        import preview as pv
        os.makedirs(preview, exist_ok=True)
        cols = {}
        for o in objs:
            m = o.active_material
            if m and m.use_nodes and "Principled BSDF" in m.node_tree.nodes:
                cols[o.name] = tuple(min(1, 0.15 + x ** (1 / 2.2)) for x in m.node_tree.nodes["Principled BSDF"].inputs[0].default_value[:3])
        cols[body_obj.name] = (0.85, 0.7, 0.62)
        for o in bpy.data.objects:
            if o.get("cast_prop"):
                objs.append(o)
                cols[o.name] = (0.55, 0.5, 0.45)
        cols.update({o.name: tl.srgb(SPEC[cid]["hair"]["color"]) for o in objs if "hair_c" in o.name})
        # the teen is only ever looked at from behind (three-quarter behind at most): never her face
        yaws = (150, 180, 210) if cid == "teen" else (0, 90, 180, 270)
        for yaw in yaws:
            pv.splat(objs, os.path.join(preview, f"{cid}-{pose}-y{yaw}.png"), yaw=yaw, colors=cols)
        if os.environ.get("CAST_HEAD_PREVIEW") and cid != "teen":
            hp = br.bone_head(arm, "head")
            hc = (hp.x, hp.y, hp.z + 0.07)
            for yaw in (0, 60, 120, 180, 270):
                pv.splat(objs, os.path.join(preview, f"{cid}-{pose}-head{yaw}.png"), yaw=yaw, colors=cols,
                         zoom=float(os.environ.get("CAST_HEAD_PREVIEW")), center_world=hc, size=(480, 480))
    if "--no-save" not in argv:
        print("SAVED", save(cid, pose))


if __name__ == "__main__":
    main()
