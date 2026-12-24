import sys, os
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(S, "..", "..", "noir-kit")); sys.path.insert(0, S); sys.path.insert(0, os.path.join(S, "stages"))
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import home
home.build(cast=True)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
cam = Vector(home.CAMERAS["kitchen"]["loc"])
scr = bpy.data.objects["lap_screen"].matrix_world.translation
for n in ("Dawn_body_eye0", "Dawn_body_eye1"):
    o = bpy.data.objects[n]
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    c = sum(vs, Vector()) / len(vs)
    r = max((v - c).length for v in vs)
    d = (c - cam).normalized()
    hit, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg, cam, d)
    print("EYE", n, "centre", tuple(round(x, 3) for x in c), "r", round(r, 4), "camera ray hits", ob.name if hit else None, "at dist", round((loc - cam).length, 3) if hit else None, "eye dist", round((c - cam).length, 3))
    # from the eye's surface toward the screen
    p = c + (scr - c).normalized() * (r + 0.002)
    hit, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg, p, (scr - p).normalized())
    print("    toward screen hits", ob.name if hit else None, round((loc - p).length, 3) if hit else None, "screen dist", round((scr - p).length, 3))
for n in ("Dawn_body_eye0", "Dawn_body_eye1", "Dawn_body"):
    o = bpy.data.objects[n]
    me = o.data
    if n == "Dawn_body":
        print("BODY mods", [(m.name, m.type, m.show_render) for m in o.modifiers])
        continue
    c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    out = sum(1 for p in me.polygons if (p.center - c).dot(p.normal) > 0)
    print("NORMALS", n, "outward", out, "of", len(me.polygons), "smooth", me.polygons[0].use_smooth, "mats", [m.name for m in me.materials],
          "visible", o.visible_camera, o.visible_diffuse, o.visible_shadow, "hide_render", o.hide_render)
m = bpy.data.materials.get("stone_Dawn")
print("STONE users", m.users if m else None)
