import os, sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/anim_beats")
import beats_common as BC
C = BC.C
import bpy
from mathutils import Vector
BC.set_clock()
mod = C.stage("detention_corridor", cast=False)
C.remove_stage_cameras()
cfg = mod.CAMERAS["door"]
cam = C.moving_camera("ref", [1], [Vector(cfg["loc"])], [Vector(cfg["aim"])], cfg["lens"], cfg["fstop"], focus="fx_door")
mod.apply_camera("door")
C.film_settings(exposure=mod.EXPOSURE, samples=16, res=(640, 360))
sc = bpy.context.scene
sc.render.filepath = sys.argv[-1]
sc.frame_set(1)
bpy.ops.render.render(write_still=True)
