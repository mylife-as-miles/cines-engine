import os, sys, math
FILM = "/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0, os.path.join(FILM, "..", "noir-kit"))
sys.path.insert(0, os.path.join(FILM, "scenes", "stages"))
import bpy  # noqa
from mathutils import Vector
import setkit as sk
sk.reset()
import game_table as gt
gt.build(cast=False)
cam = Vector(gt.CAMERAS["chain_4"]["loc"])
for k, (p, rim) in enumerate(zip(gt.S["chain"], gt.S["rims"])):
    c = Vector((p.location.x, p.location.y, gt.TOP + 0.5 * p["height"]))
    to_cam = (cam - c); to_cam.z = 0; to_cam.normalize()
    to_l = rim.location - c
    h = Vector((to_l.x, to_l.y, 0)).normalized()
    ang = math.degrees(math.acos(max(-1, min(1, to_cam.dot(h)))))
    side = "left" if to_cam.cross(h).z < 0 else "right"
    print(p.name, "rim", [round(v, 3) for v in rim.location], "angle from camera", round(ang, 1), side,
          "dist", round(to_l.length, 3), "elev", round(math.degrees(math.atan2(to_l.z, h.length * 0 + Vector((to_l.x, to_l.y)).length)), 1),
          "rot", [round(math.degrees(a)) for a in p.rotation_euler])
for n in ("two_kicker", "two_fill", "pair_kicker", "pair_fill", "cord_side", "table_sheen", "chain_face"):
    o = bpy.data.objects[n]
    print(n, [round(v, 3) for v in o.location], o.data.energy, [o2.name for o2 in o.light_linking.receiver_collection.objects])
b = bpy.data.objects["lamp_bulb"]
print("bulb z above top", round(b.location.z - gt.TOP, 4), "mouth", round(gt.S["mouth_z"] - gt.TOP, 4))
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene
cam = bpy.data.objects.new("chk", bpy.data.cameras.new("chk"))
sc.collection.objects.link(cam)
cfg = gt.CAMERAS["ring"]
cam.location = cfg["loc"]
cam.rotation_euler = (Vector(cfg["aim"]) - Vector(cfg["loc"])).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = cfg["lens"]; cam.data.sensor_width = 36; cam.data.shift_x = cfg.get("shift_x", 0)
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
for n in ("cord_side", "table_sheen", "lamp_cord", "lamp_socket"):
    o = bpy.data.objects[n]
    q = world_to_camera_view(sc, cam, o.location)
    print(n, "px", round(q.x * 1280), round((1 - q.y) * 720), "depth", round(q.z, 3), "rgb vis", o.visible_diffuse, o.visible_glossy)
rc = Vector(cfg["loc"])
print("ring cam", [round(v, 3) for v in rc], "TOP", gt.TOP)
