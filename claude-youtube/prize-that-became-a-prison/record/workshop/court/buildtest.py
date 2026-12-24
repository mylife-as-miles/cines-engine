import os, sys, time
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy
import setkit as sk
t = time.time()
sk.reset()
import courtroom as c
c.build(cast="--nocast" not in sys.argv)
print("BUILD", round(time.time() - t, 1), "s; objects", len(bpy.data.objects), "lights", len([o for o in bpy.data.objects if o.type == "LIGHT"]))
rig = [o for o in bpy.data.objects if o.type == "ARMATURE"]
if rig:
    names = [b.name for b in rig[0].pose.bones if "middle" in b.name]
    print("finger bones", names[:12])
for n in ("judge-chair", "judge_chair1_judge-chair", "dock_mic_microphone", "pew0_gallery-bench"):
    o = bpy.data.objects.get(n)
    print(n, o and tuple(round(v, 3) for v in o.location), o and round(o.rotation_euler.z * 57.3, 1))
