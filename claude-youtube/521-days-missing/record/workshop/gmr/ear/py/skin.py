import sys
R = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0] = [R + "/../../noir-kit", R, R + "/stages"]
import bpy, setkit as sk, cast_link, json
from mathutils import Matrix
sk.reset(); who = cast_link.place("parent", "stand", turn_deg=-8.0)
def show(m):
    print("MAT", m.name)
    for n in m.node_tree.nodes:
        extra = ""
        if n.type == "TEX_IMAGE": extra = f"{n.image.name if n.image else None} {tuple(n.image.size) if n.image else ''} {n.image.colorspace_settings.name if n.image else ''}"
        if n.type in ("MIX", "MATH", "VECT_MATH", "MIX_RGB"): extra = getattr(n, "blend_type", "") + " " + getattr(n, "operation", "")
        print("  ", n.type, n.name, extra, {i.name: (round(i.default_value, 4) if isinstance(i.default_value, float) else [round(v, 3) for v in i.default_value]) for i in n.inputs if hasattr(i, "default_value") and not i.links and not isinstance(i.default_value, (str, int, bool))} if n.type in ("BSDF_PRINCIPLED", "NORMAL_MAP", "BUMP", "MIX", "MATH", "TEX_NOISE") else "")
    for l in m.node_tree.links: print("     ", l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)
show(bpy.data.materials["Character surface"]); show(bpy.data.materials["parent hair strands"])
b = bpy.data.objects["parent_Fitted_body"]; print("uv", [u.name for u in b.data.uv_layers], "attrs", [(a.name, a.domain, a.data_type) for a in b.data.attributes][:20])
h = bpy.data.objects["parent_hair"]; print("hair attrs", [(a.name, a.domain, a.data_type) for a in h.data.attributes])
# the fitted hand as bone rotations
import importlib; sys.path.insert(0, "$WORK/gmr/ear/py"); pose = importlib.import_module("pose")
arm = bpy.data.objects["parent_rig"]; d = json.load(open(pose.HOME + "p6.json")); before = {n: arm.pose.bones[n].matrix_basis.copy() for n in d["segments"]}
pose.apply(who, "p6")
out = {}
for n in d["segments"]:
    pb = arm.pose.bones[n]; l, q, s = pb.matrix_basis.decompose(); l0, q0, s0 = before[n].decompose(); out[n] = ([round(v, 5) for v in q], [round(v, 5) for v in l - l0]); print("BONE", n, pb.rotation_mode, out[n], "scale", [round(v, 4) for v in s], "loc before", [round(v, 4) for v in l0])
hb = arm.matrix_world @ arm.pose.bones["hand_r"].matrix; rel = hb.inverted() @ Matrix(d["phone"]); print("PHONE in the hand", [round(v, 5) for v in rel.to_translation()], [round(v, 5) for v in rel.to_quaternion()])
json.dump({"bones": out, "phone": ([round(v, 5) for v in rel.to_translation()], [round(v, 5) for v in rel.to_quaternion()])}, open(pose.HOME + "p6_bones.json", "w"))
