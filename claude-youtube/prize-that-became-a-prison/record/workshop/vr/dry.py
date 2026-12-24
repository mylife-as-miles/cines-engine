"""Build the visiting room (no render) and report placements and where key points land in each camera."""
import os, sys, time, math
ST = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, ST)
sys.path.insert(0, os.path.join(ST, "stages"))
import bpy
from mathutils import Vector
import setkit as sk
from bpy_extras.object_utils import world_to_camera_view
cast = "--nocast" not in sys.argv
t0 = time.time()
sk.reset()
import visiting_room as vr
vr.build(cast=cast)
print(f"DRY build {time.time() - t0:.1f} s")
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
pts = {}
def add(n, p):
    pts[n] = Vector(p)
if cast:
    hs = vr._STATE["holders"]
    for n, h in hs.items():
        add(f"{n}_eyes", vr.eye_centre(h))
        rig = vr._rig(h)
        for b in ("hand_fk.L", "hand_fk.R", "forearm_fk.R", "forearm_fk.L"):
            add(f"{n}_{b}", rig.matrix_world @ rig.pose.bones[b].head)
        pv = vr.body_points(h)
        add(f"{n}_top", max(pv, key=lambda p: p.z))
        add(f"{n}_low", min(pv, key=lambda p: p.z))
    for n, hh in vr._STATE["handsets"].items():
        add(f"hs_{n}", hh.matrix_world.translation)
for i in range(6):
    add(f"fitv{i}", (vr.st.BX[i], -vr.st.FIT_Y, vr.st.H - 0.06))
    add(f"fiti{i}", (vr.st.BX[i], vr.st.FIT_Y, vr.st.H - 0.06))
add("clock", vr.st.CLOCK)
add("phone_empty", vr.FOCUS["fx_empty"])
add("phone_i2", (vr.st.BX[2] - 0.5 + 0.08, vr.st.PHONE_Y, vr.st.PHONE_Z + 0.19))
add("stool2", (vr.st.BX[2], vr.st.STOOL_Y, vr.st.STOOL_Z))
add("chair2_back", (vr.st.BX[2], -vr.st.CHAIR_Y - 0.3, 0.8))
add("counter2_edge", (vr.st.BX[2], -vr.st.CD, vr.st.TOP))
add("sill2", (vr.st.BX[2], 0, vr.st.SILL[1]))
add("head2", (vr.st.BX[2], 0, vr.st.HEAD[0]))
for cn, c in vr.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    bpy.context.view_layer.update()
    print(f"DRY camera {cn}: loc {tuple(round(v,3) for v in c['loc'])} aim {tuple(round(v,3) for v in c['aim'])}")
    for n, p in pts.items():
        v = world_to_camera_view(sc, cam, p)
        if -0.1 < v.x < 1.1 and -0.1 < v.y < 1.1 and v.z > 0:
            print(f"    {n:18s} px ({v.x * 1280:6.0f}, {(1 - v.y) * 720:5.0f}) depth {v.z:.2f}")
if cast:
    te = vr.eye_centre(vr._STATE["holders"]["Tim"])
    refl = Vector((te.x, -te.y, te.z))
    c = vr.CAMERAS["glass"]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    bpy.context.view_layer.update()
    for n, p in (("Tim reflection", refl), ("Dawn eyes", vr.eye_centre(vr._STATE["holders"]["Dawn"]))):
        v = world_to_camera_view(sc, cam, p)
        print(f"DRY glass {n}: px ({v.x * 1280:.0f}, {(1 - v.y) * 720:.0f})")
