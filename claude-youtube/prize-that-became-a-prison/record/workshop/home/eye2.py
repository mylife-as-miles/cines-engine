import sys, os, math
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(S, "..", "..", "noir-kit")); sys.path.insert(0, S); sys.path.insert(0, os.path.join(S, "stages"))
import bpy
from mathutils import Vector, Matrix
import setkit as sk
sk.reset()
import home
home.build(cast=True)
bpy.context.view_layer.update()
body = bpy.data.objects["Dawn_body"] if "Dawn_body" in bpy.data.objects else None
names = [o.name for o in bpy.data.objects if o.name.startswith("Dawn") and o.type == "MESH"]
print("MESHES", names)
for n in names:
    o = bpy.data.objects[n]
    print("MODS", n, [(m.type, getattr(m, "levels", None), getattr(m, "render_levels", None)) for m in o.modifiers],
          "adaptive", getattr(o.cycles, "use_adaptive_subdivision", None) if hasattr(o, "cycles") else None)
# set render levels into viewport, then ray-cast a grid over each eye from the kitchen camera
for n in names:
    for m in bpy.data.objects[n].modifiers:
        if m.type == "SUBSURF":
            m.levels = m.render_levels
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
cam = Vector(home.CAMERAS["kitchen"]["loc"])
def probe(tag):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    res = {}
    for e in [o for o in bpy.data.objects if "_eye" in o.name and o.type == "MESH" and o.name.startswith("Dawn")]:
        ev = e.evaluated_get(dg); me = ev.to_mesh()
        vs = [e.matrix_world @ v.co for v in me.vertices]; ev.to_mesh_clear()
        c = sum(vs, Vector()) / len(vs); r = max((v - c).length for v in vs)
        f = (c - cam).normalized(); up = Vector((0, 0, 1)); rt = f.cross(up).normalized(); up2 = rt.cross(f)
        cnt = {}
        N = 15
        for i in range(N):
            for j in range(N):
                u, v = (i / (N - 1) - 0.5) * 2 * r * 1.2, (j / (N - 1) - 0.5) * 2 * r * 1.2
                tgt = c + rt * u + up2 * v
                d = (tgt - cam).normalized()
                hit, loc, nrm, idx, ob, _ = bpy.context.scene.ray_cast(dg, cam, d)
                k = ob.name if hit else "none"
                if hit and nrm.dot(d) > 0:
                    k += "(backface)"
                cnt[k] = cnt.get(k, 0) + 1
        res[e.name] = cnt
    print("EYE", tag, res, flush=True)
probe("as built")
# try remedies: more forward / larger eyes (applied on top of the build's 2 mm / 6 %)
for fwd, grow in ((0.001, 1.03), (0.0015, 1.05)):
    home.seat_eyes(bpy.data.objects["Dawn"], forward=fwd, grow=grow)
    probe(f"extra fwd {fwd} grow {grow}")
