import os, sys, time, math
ROOT = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path.insert(0, os.path.join(ROOT, "..", "..", "noir-kit"))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "stages"))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
t0 = time.time()
sk.reset()
import lake_town as lt
lt.build(cast=False)
print("BUILD", round(time.time() - t0, 1), "s; objects", len(bpy.data.objects), "lights", len(lt.st.LIGHTS))
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
st, H = lt.st, lt.house.H
import numpy as np
def pts_for(base):
    P = {}
    if base == "lake":
        for az in (20, 35, 52, 70, 85):
            r = 15000.0
            # find the range crest along this azimuth (max elevation angle)
            cam = Vector(lt.LAKE["loc"])
            best = None
            for d in np.arange(2000, 40000, 100):
                x = cam.x + d * math.sin(math.radians(az)); y = cam.y + d * math.cos(math.radians(az))
                z = float(st.h_far(np.array(x), np.array(y)))
                e = math.atan2(z - cam.z, d)
                if best is None or e > best[0]:
                    best = (e, (x, y, z), d)
            P[f"crest_az{az}_d{int(best[2])}"] = best[1]
            P[f"horizon_az{az}"] = (cam.x + 1e6 * math.sin(math.radians(az)), cam.y + 1e6 * math.cos(math.radians(az)), 0.0)
        for nm in ("tlamp0_lens", "tlamp1_lens", "shack_sign", "dock_deck", "slamp2_lens", "slamp0_lens"):
            o = bpy.data.objects.get(nm)
            if o: P[nm] = tuple(o.matrix_world.translation)
        for y in (-90, -60, -30, 0, 30):
            P[f"road_y{y}"] = (float(st.xs(y)) - 30.0, y, 3.07)
            P[f"water_y{y}"] = (float(st.xs(y)), y, 0.0)
        x0, x1, y = st.OBJ["dock"]
        P["dock_end"] = (x1, y, 1.0)
    elif base == "street":
        for k in range(11):
            o = bpy.data.objects.get(f"mpole{k}_lamp_lens") or bpy.data.objects.get(f"mpole{k}_lamp")
            if o: P[o.name] = tuple(o.matrix_world.translation)
        for nm in ("tlamp0_lens", "tlamp1_lens", "msign_face_s", "car_m1", "car_m4", "car_s1", "car_s2", "car_s3", "car_cafe", "cafe_sign", "motel_walls"):
            o = bpy.data.objects.get(nm)
            if o: P[nm] = tuple(o.matrix_world.translation)
        P["street_end_T"] = (-34.0, 0.0, 3.1)
        P["lake_far"] = (3000.0, 0.0, 0.0)
        P["street_near"] = (-430.0, 0.0, float(st.flat_z(-430, 0)))
    else:
        P["lamp"] = H["lamp"]; P["door"] = H["door"]; P["lit_window"] = H["lit_window"]
        P["win_ground"] = H["win_ground"]
        P["house_SB_corner_eave"] = (-274.4, 145.5, H["FF"] + 5.6)
        P["house_SB_corner_ground"] = (-274.4, 145.5, H["zg"])
        P["house_NF_corner_ridge"] = (-279.2, 154.5, H["FF"] + 5.6 + 3.36)
        P["steps"] = H["steps"]
        P["spruce0"] = (-292.0, 165.0, 20.0)
        for az in (78, 85, 92, 100):
            cam = Vector(lt.CAMERAS[base]["loc"])
            P[f"horizon_az{az}"] = (cam.x + 1e6 * math.sin(math.radians(az)), cam.y + 1e6 * math.cos(math.radians(az)), 0.0)
            P[f"lake400_az{az}"] = (cam.x + 420 * math.sin(math.radians(az)), cam.y + 420 * math.cos(math.radians(az)), 0.0)
    return P
for name in ("lake", "street", "porch", "window"):
    c = lt.CAMERAS[name]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], clip_end=90000.0)
    cam["stage_camera"] = name
    lt.apply_camera(name)
    bpy.context.view_layer.update()
    print(f"== {name}: loc {tuple(round(v, 2) for v in c['loc'])} aim {tuple(round(v, 2) for v in c['aim'])} lens {c['lens']}")
    for k, p in pts_for(name).items():
        v = world_to_camera_view(sc, cam, Vector(p))
        print(f"   {k:28s} x {v.x:6.3f}  y {v.y:6.3f}  d {v.z:9.1f}  {'IN' if 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0 else '--'}")
