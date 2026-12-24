import sys, os, json
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path.insert(0, os.path.join(R,"..","..","noir-kit")); sys.path.insert(0,R); sys.path.insert(0,os.path.join(R,"stages"))
import bpy
import setkit as sk
sk.reset()
import relay_void as rv
import os as _o
if _o.environ.get("LINECAM"):
    v=[float(x) for x in _o.environ["LINECAM"].split(",")]
    for k in rv.CAMERAS:
        if k.startswith("line"): rv.CAMERAS[k].update(loc=tuple(v[0:3]),aim=tuple(v[3:6]),lens=v[6])
if _o.environ.get("BASEAT"):
    rv.BASE_AT=tuple(float(x) for x in _o.environ["BASEAT"].split(","))
if _o.environ.get("HSCAM"):
    v=[float(x) for x in _o.environ["HSCAM"].split(",")]
    rv.CAMERAS["handset"].update(loc=tuple(v[0:3]),aim=tuple(v[3:6]),lens=v[6])
rv.build(cast=False)
sc=bpy.context.scene
res=(1280,720)
def box(objs):
    return rv._bbox_px(sc, objs, res)
for n in _o.environ.get("CAMS","line_1111,headset,handset,laptop").split(","):
    c=rv.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    cam=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=c.get("focus"),fstop=c.get("fstop",4.0)); cam["stage_camera"]=n
    sc.render.resolution_x, sc.render.resolution_y = res
    bpy.context.view_layer.update()
    print("CAM",n)
    for i,objs in enumerate(rv.S["pool_objs"]):
        print("  pool",i+1,"box",box(objs))
    seg=[box([s]) for s in rv.S["segments"]]
    for hn in ("handset","charging_base","headset"):
        hh=bpy.data.objects[hn]; print("   obj",hn,box([o for o in [hh]+list(hh.children_recursive) if o.type=="MESH"]))
    print("  segs",seg)
    if n.startswith("line"):
        w=rv.words(sc,res)
        for x in w["words"]: print("  WORD",x["word"],x["word_px"],"maxw",x["max_width_px"],"clear",x["clear_of_objects"],"centre",x["pool_centre_px"],"rim",x["near_rim_px"])
        print("  phone screen", rv.sk.screen_frame_metadata(n, sc, res, bpy.data.objects["screen_phone"])["corners"])
    if n=="laptop":
        print("  laptop screen", rv.sk.screen_frame_metadata(n, sc, res, bpy.data.objects["screen_laptop"])["corners"])
print("NODES", [nd.bl_idname for nd in bpy.data.node_groups["relay glow"].nodes] if "relay glow" in bpy.data.node_groups else None)
rv.apply_camera("line_1111")
print("NODES", [nd.bl_idname for nd in bpy.data.node_groups["relay glow"].nodes] if "relay glow" in bpy.data.node_groups else None)
