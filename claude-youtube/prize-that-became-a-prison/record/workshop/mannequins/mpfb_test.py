import sys, bpy, importlib, traceback
def dyn(suffix, key):
    for m in list(sys.modules):
        if m.endswith(suffix):
            return getattr(importlib.import_module(m), key)
    raise ValueError(suffix)
bpy.ops.wm.read_factory_settings(use_empty=True)
print("ENABLE", bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb"))
HumanService = dyn("mpfb.services.humanservice", "HumanService")
TargetService = dyn("mpfb.services.targetservice", "TargetService")
HOP = dyn("mpfb.entities.objectproperties", "HumanObjectProperties")
for name, gender, x in (("woman", 0.0, -0.6), ("man", 1.0, 0.6)):
    try:
        h = HumanService.create_human()
        h.name = name; h.location = (x, 0, 0)
        for k, v in (("gender", gender), ("age", 0.5), ("muscle", 0.5), ("weight", 0.5)):
            HOP.set_value(k, v, entity_reference=h)
        TargetService.reapply_macro_details(h)
        bpy.context.view_layer.update()
        print("HUMAN", name, len(h.data.vertices), "verts", tuple(round(d, 2) for d in h.dimensions), "vgroups", len(h.vertex_groups),
              [g.name for g in h.vertex_groups][:25])
    except Exception:
        traceback.print_exc()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
