import sys, bpy, importlib, traceback
def dyn(suffix, key):
    for m in list(sys.modules):
        if m.endswith(suffix):
            return getattr(importlib.import_module(m), key)
    raise ValueError(suffix)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
bpy.ops.preferences.addon_enable(module="rigify")
HS = dyn("mpfb.services.humanservice", "HumanService"); RS = dyn("mpfb.services.rigservice", "RigService")
TS = dyn("mpfb.services.targetservice", "TargetService"); HOP = dyn("mpfb.entities.objectproperties", "HumanObjectProperties")
h = HS.create_human()
for k, v in (("gender", 0.0), ("height", 0.55)): HOP.set_value(k, v, entity_reference=h)
TS.reapply_macro_details(h)
try:
    meta = HS.add_builtin_rig(h, "rigify.human")
    print("META", meta.name, len(meta.data.bones))
    rig = RS.generate_rigify_rig(meta, meta_rig_action="delete")
    print("RIG", rig.name, len(rig.data.bones), "controls sample", [b.name for b in rig.pose.bones if b.name in ("upper_arm_fk.L","forearm_fk.L","hand_fk.L","head","neck","chest","foot_ik.L","upper_arm_parent.L","f_index.01_master.L")])
    print("BODY parent", h.parent.name if h.parent else None, "mods", [(m.type, getattr(m, "object", None) and m.object.name) for m in h.modifiers])
    print("IK_FK", rig.pose.bones["upper_arm_parent.L"].get("IK_FK"))
    bpy.context.view_layer.update()
    print("HEIGHT", round(h.dimensions.z, 3), "rig scale", tuple(rig.scale))
except Exception:
    traceback.print_exc()
