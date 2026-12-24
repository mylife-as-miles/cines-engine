"""state.py DIR OUT CAM[,CAM]: what the stage hands to the renderer for the last camera named, without a render and without the plants."""
import json, os, sys
S = "$WORK"
ST = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
D, OUT, CAMS = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
for p in (os.path.join(ST, "..", "..", "noir-kit"), ST, ST + "/stages", D):
    sys.path.insert(0, p)
sys.dont_write_bytecode = True
sys.argv = ["shoot.py", "--", "desert_late", CAMS[-1], "x.png"]
import bpy
import setkit as sk
import desert_road_set as rs
rs.vegetation = rs.fences_none = lambda *a: None
rs.fences = lambda *a: None
for k in ("terrain", "road", "delineators", "pole_line", "hills"):          # the place itself has no part in the change: lights, cars, pigments have
    setattr(rs, k, lambda *a: None)
sk.reset()
import desert_late as mod
assert os.path.dirname(os.path.abspath(mod.__file__)) == os.path.abspath(D)
mod.build()
got = {}
def r(v):
    if isinstance(v, (str, bool, int)): return v
    try: return [round(float(x), 9) for x in v]
    except TypeError: return round(v, 9) if isinstance(v, float) else (v if isinstance(v, (int, bool, str)) else str(v))
def tree(nt):
    out = {}
    for n in nt.nodes:
        d = {"t": n.bl_idname, "in": [[i.identifier, i.is_linked, r(i.default_value) if hasattr(i, "default_value") and i.type != "SHADER" else None] for i in n.inputs]}
        if n.bl_idname in ("ShaderNodeValue", "ShaderNodeRGB"): d["out"] = r(n.outputs[0].default_value) if n.bl_idname.endswith("RGB") else r(float(n.outputs[0].default_value))
        if hasattr(n, "color_ramp"): d["ramp"] = [n.color_ramp.interpolation] + [[round(e.position, 9), r(e.color)] for e in n.color_ramp.elements]
        for k in ("operation", "blend_type", "interpolation_type", "attribute_name"):
            if hasattr(n, k): d[k] = getattr(n, k)
        out[n.name] = d
    return {"n": out, "l": sorted([l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier] for l in nt.links)}
def shoot(out, samples, res, exposure, world, states, main, keep=None, sky_group="sky", clip=None, **dev):
    w = bpy.data.worlds.new("sky"); w.use_nodes = True; world(w)
    got["shoot"] = [samples, list(res), exposure, states, main, keep, clip, json.loads(json.dumps(dev))]
    got["world"] = tree(w.node_tree)
mod.SP.shoot = shoot
for c in CAMS:
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    k = mod.CAMERAS[c]
    f = k.get("focus"); f = f if f and f in bpy.data.objects else None
    cam = sk.camera(k["loc"], k["aim"], lens=k.get("lens", 35), focus=f, fstop=k.get("fstop", 4.0), clip_end=k["clip_end"])
    cam["stage_camera"] = c
    sk.render("x.png", 14, (1600, 900), exposure=k.get("exposure", 0.0), noise_threshold=0.03)
bpy.context.view_layer.update()
got["groups"] = sorted(g.name for g in bpy.context.view_layer.lightgroups)
got["objects"] = {}
for o in bpy.data.objects:
    d = [o.type, o.hide_render, o.lightgroup, o.visible_camera, o.visible_glossy, [r(x) for x in o.matrix_world], [m.material.name if m.material else None for m in o.material_slots]]
    if o.type == "LIGHT":
        l = o.data
        d.append([l.type, l.energy, r(l.color), getattr(l, "angle", None), getattr(l, "shadow_soft_size", None), getattr(l, "spot_size", None), getattr(l, "spot_blend", None)])
    if o.type == "CAMERA": d.append([o.data.lens, o.data.shift_y, o.data.dof.use_dof, o.data.dof.aperture_fstop])
    got["objects"][o.name] = d
got["materials"] = {m.name: tree(m.node_tree) for m in bpy.data.materials if m.node_tree}
got["node_groups"] = {g.name: tree(g) for g in bpy.data.node_groups}
json.dump(got, open(OUT, "w"), sort_keys=True, default=str)
print("STATE", CAMS, len(got["objects"]), "objects", len(got["materials"]), "materials", got["groups"], got["shoot"][4], got["shoot"][7], flush=True)
