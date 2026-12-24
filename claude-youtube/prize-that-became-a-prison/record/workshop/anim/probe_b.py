import os, sys, time
PROD = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
for p in (os.path.join(PROD, "..", "noir-kit"), os.path.join(PROD, "scenes"), os.path.join(PROD, "scenes", "stages")):
    sys.path.insert(0, p)
import bpy
import setkit as sk
t0 = time.time()
sk.reset()
import checkin_hall as ch
ch.build(cast=True)
print("BUILD", time.time() - t0)
d = bpy.data.objects["Dawn"]
rig = bpy.data.objects[d["rig"]]
print("RIG", rig.name, "scale", tuple(rig.scale), "holder", tuple(d.location), d.rotation_euler.z)
names = [b.name for b in rig.pose.bones if not b.name.startswith(("DEF-", "ORG-", "MCH-"))]
print("CTRL", names)
for b in rig.pose.bones:
    if b.keys():
        print("PROP", b.name, {k: b[k] for k in b.keys() if not k.startswith("_")})
print("OBJECTS", len(bpy.data.objects))
print("DAWN CHILDREN", [o.name for o in d.children_recursive][:40])
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], compress=False)
print("SAVED", time.time() - t0)
