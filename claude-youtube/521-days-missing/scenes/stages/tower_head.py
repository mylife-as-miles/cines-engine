"""Stage: the head of the cell tower of tower.py, seen closer from the foot of its hill (v2-05-03, "It had no cellular service."):
the antenna panels and drums as dark shapes before the cloud that the moon lights from behind. The lamp on its top stays dark.
The same set as tower.py with a longer lens; the sky there is painted over the lens's own rays, so lens and tilt are set before it is built.

    python3 tools/room_queue.py add --env LAYERS_DIR=<a folder of its own> 3 tower_head head out/stages/tower/color.png --res 1600x900 --spp 24
        --noise-threshold 0.03 --deliver 1920x1080
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402,F401
import tower as T  # noqa: E402

T.PITCH, T.YAW, T.LENS = 34.5, -4.5, 48.0                                  # the lamp high on the left third, the moonlit cloud beside it
T.CAMERAS["head"] = dict(loc=tuple(T.EYE), aim=tuple(T._aim()), lens=T.LENS, focus="fx_head", fstop=2.8, signal=False)
CAMERAS = {"head": T.CAMERAS["head"]}
T.MIX = dict(T.MIX, sky=T.g((1.55, 1.62, 1.70), 1.0), moon=T.g((0.42, 0.78, 1.30), 2.6), air=T.g((0.16, 0.44, 1.10), 1.2))     # closer and without the hut's lamp: more of the moon
EXPOSURE = T.EXPOSURE
build = T.build
frame_metadata = T.frame_metadata
