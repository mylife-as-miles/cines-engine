import sys, time, os
W = "$WORK/canyon/work"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, W)
import bpy
import setkit as sk
t0 = time.time()
sk.reset()
import canyon_river as cr
cr.build()
print("build", round(time.time() - t0, 1), "s; objects", len(bpy.data.objects))
for n in cr.CAMERAS:
    cr.apply_camera(n)
import canyon_river_set as st
print("rail blocks verts", len(st.OBJ["rail_blocks"].data.vertices), "bolts", len(st.OBJ["rail_bolts"].data.vertices))
print("close phone width", cr._WIDTH_CLOSE, "C_CLOSE", cr.C_CLOSE.round(3), "cam road", cr.C_ROAD.round(2))
print("total", round(time.time() - t0, 1))
sp = st.OBJ["caustic_spot"]
print("caustic spot", tuple(round(v, 3) for v in sp.location), "phone", cr.PH_CLOSE.round(3), "energy", sp.data.energy,
      "volscatter", sp.visible_volume_scatter, "canyon_light volscatter", st.OBJ["canyon_light"].visible_volume_scatter,
      "rim az", st.RIM["azimuth"])
