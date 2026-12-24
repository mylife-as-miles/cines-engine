import os, sys, time
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/anim_tests")
import common as C
import bpy
t0 = time.time()
mod = C.stage("evidence_table", cast=False)
import people
d = people.dawn()
print("DAWN built", time.time() - t0)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
