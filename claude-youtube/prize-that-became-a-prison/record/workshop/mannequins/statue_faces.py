import sys, bpy, importlib, math, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
def dyn(suffix, key):
    for m in list(sys.modules):
        if m.endswith(suffix):
            return getattr(importlib.import_module(m), key)
    raise ValueError(suffix)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
HumanService = dyn("mpfb.services.humanservice", "HumanService")
TargetService = dyn("mpfb.services.targetservice", "TargetService")
HOP = dyn("mpfb.entities.objectproperties", "HumanObjectProperties")
import setkit as sk
stone = sk.mat("matte", (0.5, 0.5, 0.51), 0.6)
def statue_eyes(h, m):
    """Fill the eye sockets with matte eyeballs placed from MakeHuman's hidden eye helpers."""
    dg = bpy.context.evaluated_depsgraph_get()
    # evaluate without the helper mask so the helper vertices are present
    mask = h.modifiers.get("Hide helpers"); mask.show_viewport = False
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    me = h.evaluated_get(dg).to_mesh()
    for side in ("l", "r"):
        gi = h.vertex_groups[f"helper-{side}-eye"].index
        pts = [h.matrix_world @ v.co for v in me.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)]
        c = sum(pts, Vector()) / len(pts)
        r = max((p - c).length for p in pts) * 0.97
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r, matrix=Matrix.Translation(c))
        em = bpy.data.meshes.new(f"{h.name}_eye_{side}"); bm.to_mesh(em); bm.free()
        for p in em.polygons: p.use_smooth = True
        eo = bpy.data.objects.new(em.name, em); bpy.context.scene.collection.objects.link(eo); eo.data.materials.append(m)
    h.evaluated_get(dg).to_mesh_clear()
    mask.show_viewport = True
for name, gender, x, vals in (("woman", 0.0, -0.32, {"height": 0.55}), ("man", 1.0, 0.32, {"age": 0.65})):
    h = HumanService.create_human(); h.name = name
    v = {"gender": gender, "age": 0.5, "muscle": 0.5, "weight": 0.5}; v.update(vals)
    for k, val in v.items(): HOP.set_value(k, val, entity_reference=h)
    TargetService.reapply_macro_details(h)
    h.location = (x, 0, 0)
    bpy.context.view_layer.update()
    h.data.materials.clear(); h.data.materials.append(stone)
    for p in h.data.polygons: p.use_smooth = True
    h.modifiers.new("smooth", "SUBSURF").levels = 1
    statue_eyes(h, stone)
sk.box("bg", (6, 0.1, 4), (0, 1.2, 1.5), sk.mat("bg", (0.02, 0.022, 0.026), 0.9))
spot = bpy.data.lights.new("key", "SPOT"); spot.energy = 120; spot.spot_size = math.radians(40); spot.color = (0.86, 0.93, 1.0); spot.shadow_soft_size = 0.15
so = bpy.data.objects.new("key", spot); bpy.context.scene.collection.objects.link(so); so.location = (-0.9, -1.2, 2.3)
t = bpy.data.objects.new("t", None); bpy.context.scene.collection.objects.link(t); t.location = (0, 0, 1.5)
c = so.constraints.new("TRACK_TO"); c.target, c.track_axis, c.up_axis = t, "TRACK_NEGATIVE_Z", "UP_Y"
sk.area_light("rim", (1.2, 0.8, 1.9), (0.5, 0.5), 30, (0.7, 0.8, 1.0), rot=(math.radians(-60), 0, math.radians(125)))
for i, (camloc, aim) in enumerate((((0.05, -1.35, 1.52), (0.0, 0, 1.5)), ((0.95, -1.05, 1.55), (0.0, 0, 1.5)))):
    sk.camera(camloc, aim, lens=58)
    sk.render(sys.argv[-1].replace(".png", f"_{i}.png"), 32, (1280, 720), exposure=0.0, world=0.0)
