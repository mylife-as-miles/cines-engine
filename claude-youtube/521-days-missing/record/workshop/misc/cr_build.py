import sys, os, time
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import bpy
import setkit as sk
t=time.time()
sk.reset()
import canyon_river as cr
cr.build()
print("build", time.time()-t, len(bpy.data.objects), sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH' and o.data.users==1))
import canyon_river_set as st
for n in cr.CAMERAS:
    cr.apply_camera(n)
