"""Stage: the agents' call room (call_room) over the seated agent's shoulder, closer, for a shot in which the laptop shows a real public
post (v2-08-04): camera `laptop` = call_room's `over` through a longer lens. Its light groups are kept in LAYERS_DIR as
call_room_laptop.npz, with the screen's corners in call_room_laptop.json; tools/photo_clips.py s2 lays the picture in and turns
the laptop's own light from the signal's orange to what that picture gives.

    LAYERS_DIR=<dir> <bpy python> -I scenes/shoot.py -- call_laptop laptop out.png [--res 960x540 --spp 24]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402

import setkit as sk  # noqa: E402
import call_room as cr  # noqa: E402

EXPOSURE = cr.EXPOSURE
CAMERAS = {"laptop": dict(cr.CAMERAS["over"], lens=74, aim=(-0.030, -0.72, 0.885), fstop=3.5, beat="v2-08-04")}


def build(cast=True):
    cr.CAMERAS.update(CAMERAS)                                             # this process only
    cr.MIX["laptop"] = cr.MIX["over"]
    cr.build(cast)
    inner = sk.render

    def render(path, spp=64, res=(1920, 1080), **kw):
        inner(path, spp, res, **kw)
        where = os.environ.get("LAYERS_DIR")
        if where:
            sc = bpy.context.scene
            note = sk.screen_frame_metadata("laptop", sc, res, bpy.data.objects["screen_laptop"])
            pins = [[note["corners"][k][0] / res[0], note["corners"][k][1] / res[1]] for k in ("top_left", "top_right", "bottom_right", "bottom_left")]
            with open(os.path.join(where, "call_room_laptop.json"), "w") as f:
                json.dump(dict(camera="laptop", res=list(res), spp=spp, exposure=kw.get("exposure", EXPOSURE), pins=pins), f, indent=1)
    sk.render = render
