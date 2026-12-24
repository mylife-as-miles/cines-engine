import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
d = bpy.data.objects["Dawn"]; rig = bpy.data.objects[d["rig"]]
for b in rig.pose.bones:
    if any(k in b.name for k in ("foot", "toe", "heel", "_ik", "torso", "hips", "root", "MCH-foot", "thigh_ik")) and not b.name.startswith("DEF"):
        print(b.name, "parent", b.parent.name if b.parent else None, "head", tuple(round(v,3) for v in (rig.matrix_world @ b.head)), "rotmode", b.rotation_mode, "locks", tuple(b.lock_location))
print("body mods", [(m.type, m.name) for m in bpy.data.objects[d["body"]].modifiers])
for n in ("Dawn_female_elegantsuit01","Dawn_shoes04"):
    print(n, [(m.type, m.name) for m in bpy.data.objects[n].modifiers])
print("drivers", sum(len(o.animation_data.drivers) for o in bpy.data.objects if o.animation_data))
import collections
c = collections.Counter()
for o in bpy.data.objects:
    if o.animation_data:
        for dr in o.animation_data.drivers:
            c[(dr.driver.type, dr.driver.use_self, dr.driver.is_simple_expression if dr.driver.type=='SCRIPTED' else None)] += 1
print(c)
for k in ("desk0_passport_front","desk0_payment_card","pos0_hand flag2"):
    o = bpy.data.objects.get(k); print(k, o and o.type)
