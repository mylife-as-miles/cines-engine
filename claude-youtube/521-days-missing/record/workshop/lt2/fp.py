"""A fingerprint of what a stage builds: fp.py <stages dir> <cam,cam> out.json"""
import sys, os, json, hashlib
d, cams, out = sys.argv[1:4]; RT = os.environ["ROOT"]
sys.path[:0] = [d, RT + "/scenes", RT + "/scenes/stages", RT + "/../noir-kit"]
sys.argv = ["x", "--", "lake_town", cams, "x"]
import bpy, numpy as np
import setkit as sk
sk.reset()
import lake_town as lt
assert lt.__file__.startswith(d), lt.__file__
lt.build()
def h(*a): return hashlib.md5("|".join(str(x) for x in a).encode()).hexdigest()[:10]
def val(s):
    try: v = s.default_value
    except AttributeError: return None
    try: return tuple(round(float(x), 6) for x in v)
    except TypeError: return round(v, 6) if isinstance(v, float) else str(v)
def tree(nt):
    A = []
    for n in nt.nodes:
        A.append((n.bl_idname, n.name, [val(i) for i in n.inputs], getattr(n, "operation", ""), getattr(n, "blend_type", ""), n.node_tree.name if n.type == "GROUP" else "",
                  [(round(e.position, 5), tuple(round(c, 5) for c in e.color)) for e in n.color_ramp.elements] if n.type == "VALTORGB" else ""))
    return h(A, [(l.from_node.name, l.from_socket.name, l.to_node.name, l.to_socket.name) for l in nt.links])
me = {}
def mesh(m):
    if m.name not in me:
        v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", v); me[m.name] = h(len(m.polygons), hashlib.md5(np.round(v, 4).tobytes()).hexdigest(), [x.name if x else "" for x in m.materials])
    return me[m.name]
bpy.context.view_layer.update()
R = dict(obj={}, mat={m.name: tree(m.node_tree) for m in bpy.data.materials if m.use_nodes}, grp={n.name: tree(n) for n in bpy.data.node_groups})
for o in bpy.data.objects:
    M = [round(x, 4) for r in o.matrix_world for x in r]
    e = mesh(o.data) if o.type == "MESH" else (o.data.type, round(o.data.energy, 3), [round(c, 4) for c in o.data.color]) if o.type == "LIGHT" else o.type
    R["obj"][o.name] = h(M, e, [(m.type, m.name) for m in o.modifiers], sorted(c.name for c in o.users_collection), o.visible_shadow, o.visible_camera)
R["cams"] = {k: {a: str(b) for a, b in v.items()} for k, v in lt.CAMERAS.items()}
R["show"] = {k: sorted(v) for k, v in lt.SHOW.items()}; R["trim"] = lt.TRIM
json.dump(R, open(out, "w")); print("FP", len(R["obj"]), "objects", len(R["mat"]), "materials", flush=True)
