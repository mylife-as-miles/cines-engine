import sys, os, math
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(S, "..", "..", "noir-kit")); sys.path.insert(0, S); sys.path.insert(0, os.path.join(S, "stages"))
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import cast as castkit, rigged
h = castkit.person("Dawn", gender=0.0, height_cm=168, age=0.45, hair="bun")
rig = rigged.rig_of(h)
pb = rig.pose.bones
print([b.name for b in pb if "middle" in b.name and b.name.endswith(".R")])
print([b.name for b in pb if "thumb" in b.name and b.name.endswith(".R")])
def chain():
    bpy.context.view_layer.update()
    mw = rig.matrix_world
    out = []
    for n in ("DEF-f_middle.01.R", "DEF-f_middle.02.R", "DEF-f_middle.03.R"):
        b = pb[n]
        out.append((mw.to_3x3() @ (b.tail - b.head)).normalized())
    angs = [math.degrees(out[i].angle(out[i + 1])) for i in range(2)]
    return [round(a, 1) for a in angs]
m = pb["f_middle.01_master.R"]
m.rotation_mode = "XYZ"
for c in (0, 10, 20, 30):
    m.rotation_euler.x = math.radians(c)
    d01 = pb["DEF-f_middle.01.R"]
    print("master", c, "inter-segment angles", chain())
m.rotation_euler.x = 0
for c in (0, 20, -20):
    for n in ("f_middle.02.R", "f_middle.03.R"):
        pb[n].rotation_mode = "XYZ"; pb[n].rotation_euler.x = math.radians(c)
    print("segments", c, "inter-segment angles", chain())
# palm normal side check: with +20, does the tip move toward the palm (hand's local -Z?) compare tip positions
bpy.context.view_layer.update()
mw = rig.matrix_world
hand = pb["hand_fk.R"] if "hand_fk.R" in pb else pb["DEF-hand.R"]
for c in (0, 20):
    for n in ("f_middle.02.R", "f_middle.03.R"):
        pb[n].rotation_euler.x = math.radians(c)
    bpy.context.view_layer.update()
    tip = mw @ pb["DEF-f_middle.03.R"].tail
    print("curl", c, "tip world", tuple(round(v, 3) for v in tip))
for n in ("f_middle.02.R", "f_middle.03.R"):
    pb[n].rotation_euler.x = 0
for c in (0, 20):
    pb["thumb.02.R"].rotation_mode = "XYZ"; pb["thumb.03.R"].rotation_mode = "XYZ"
    pb["thumb.02.R"].rotation_euler.x = math.radians(c); pb["thumb.03.R"].rotation_euler.x = math.radians(c)
    bpy.context.view_layer.update()
    print("thumb curl", c, "tip", tuple(round(v, 3) for v in mw @ pb["DEF-thumb.03.R"].tail))
