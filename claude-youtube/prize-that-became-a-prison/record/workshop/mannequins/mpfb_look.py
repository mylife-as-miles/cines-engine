import sys, bpy, importlib, math, mathutils
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
def dyn(suffix, key):
    for m in list(sys.modules):
        if m.endswith(suffix):
            return getattr(importlib.import_module(m), key)
    raise ValueError(suffix)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
try:
    r = bpy.ops.preferences.addon_enable(module="rigify"); print("RIGIFY", r)
except Exception as e:
    print("RIGIFY missing:", repr(e)[:120])
HumanService = dyn("mpfb.services.humanservice", "HumanService")
TargetService = dyn("mpfb.services.targetservice", "TargetService")
HOP = dyn("mpfb.entities.objectproperties", "HumanObjectProperties")
import setkit as sk, rigged
matte = sk.mat("matte", (0.55, 0.55, 0.56), 0.55)
def fill_face_holes(h):
    """Close the eye and mouth openings (faces only, no new vertices, so shape keys and weights survive)."""
    import bmesh
    me = h.data
    body = h.vertex_groups["body"].index
    isbody = [any(g.group == body for g in v.groups) for v in me.vertices]
    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    top = max(v.co.z for v in bm.verts if isbody[v.index])
    edges = [e for e in bm.edges if e.is_boundary and all(isbody[v.index] for v in e.verts)
             and all(v.co.z > top - 0.25 and v.co.y < 0.06 for v in e.verts)]
    res = bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    print("FILLED", len(res["faces"]), "faces from", len(edges), "boundary edges")
    bm.to_mesh(me); bm.free()

def faceless(h):
    """A store-mannequin face: the front of the head is wrapped onto a smooth egg fitted to the head, then softened."""
    import bmesh
    from mathutils import Vector, Matrix
    bpy.context.view_layer.update()
    me = h.data
    body = h.vertex_groups["body"].index
    vs = [v for v in me.vertices if any(g.group == body for g in v.groups)]
    top = max(v.co.z for v in vs); chin = top - 0.235
    head = [v.co for v in vs if v.co.z > chin + 0.02 and abs(v.co.x) < 0.11]
    lo = Vector([min(c[i] for c in head) for i in range(3)]); hi = Vector([max(c[i] for c in head) for i in range(3)])
    c = (lo + hi) / 2; r = (hi - lo) / 2
    egg_me = bpy.data.meshes.new(h.name + "_egg"); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((r.x * 0.92, r.y * 0.98, r.z * 1.0, 1)))
    bm.to_mesh(egg_me); bm.free()
    egg = bpy.data.objects.new(h.name + "_egg", egg_me); bpy.context.scene.collection.objects.link(egg)
    egg.parent = h
    for k in ("visible_camera", "visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        setattr(egg, k, False)
    vg = h.vertex_groups.new(name="face_wrap")
    for v in vs:
        co = v.co
        if co.z > chin and co.y < c.y:
            w = min(1.0, (co.z - chin) / 0.05) * min(1.0, (c.y - co.y) / 0.03) * max(0.0, 1.0 - max(0.0, abs(co.x) - 0.045) / 0.035)
            if w > 0:
                vg.add([v.index], min(1.0, w), "REPLACE")
    sw = h.modifiers.new("faceless", "SHRINKWRAP"); sw.target = egg; sw.vertex_group = "face_wrap"
    sw.wrap_method = "NEAREST_SURFACEPOINT"; sw.wrap_mode = "ON_SURFACE"
    sm = h.modifiers.new("soften", "SMOOTH"); sm.vertex_group = "face_wrap"; sm.factor = 0.8; sm.iterations = 12
    return h

row = []
for name, gender, x, smooth in (("woman", 0.0, -1.6, False), ("woman_tall", 0.0, -0.55, False), ("man", 1.0, 0.55, False), ("man_older", 1.0, 1.65, False)):
    h = HumanService.create_human(); h.name = name
    vals = {"gender": gender, "age": 0.5, "muscle": 0.5, "weight": 0.5}
    if name == "woman_tall": vals.update(height=0.75, proportions=0.8)
    if name == "man_older": vals.update(age=0.92, weight=0.62, muscle=0.4)
    for k, v in vals.items():
        HOP.set_value(k, v, entity_reference=h)
    TargetService.reapply_macro_details(h)
    if smooth: faceless(h)
    h.data.materials.clear(); h.data.materials.append(matte)
    h.location = (x, 0, 0)
    print("MODS", name, [(m.type, m.name) for m in h.modifiers])
ref = rigged.figure("Structure", 1.75, rigged.Outfit(top=(0.55,0.55,0.56), bottom=(0.55,0.55,0.56), shoes=(0.5,0.5,0.5)), location=(2.75, 0, 0))
sk.box("floor", (30, 30, 0.02), (0, 0, -0.01), sk.mat("f", (0.3, 0.3, 0.3)))
for loc, en in (((-3, -5, 5), 1200), ((5, -3, 3), 400), ((0, 5, 4), 700)):
    l = sk.area_light("k", loc, (4, 4), en); c = l.constraints.new("TRACK_TO"); c.target = bpy.data.objects["floor"]
sk.camera((0.55, -6.6, 1.0), (0.55, 0, 0.92), lens=40)
sk.render(sys.argv[-1], 20, (1600, 640), exposure=0.0, world=0.12)
# a close look at the heads
cam = bpy.context.scene.camera
bpy.data.objects["aim"].location = (-0.45, 0, 1.42); cam.location = (-0.45, -3.4, 1.45); cam.data.lens = 70
sk.render(sys.argv[-1].replace(".png", "_heads.png"), 20, (1600, 640), exposure=0.0, world=0.12)
