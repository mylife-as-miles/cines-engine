import sys, os, math
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(S, "..", "..", "noir-kit")); sys.path.insert(0, S); sys.path.insert(0, os.path.join(S, "stages"))
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import home
orig = home.seat_eyes
def pos(tag):
    bpy.context.view_layer.update()
    for n in ("Dawn_body_eye0", "Dawn_body_eye1"):
        e = bpy.data.objects[n]
        c = sum((e.matrix_world @ v.co for v in e.data.vertices), Vector()) / len(e.data.vertices)
        print("EYEPOS", tag, n, tuple(round(x, 3) for x in c), "scale", tuple(round(x, 3) for x in e.matrix_world.to_scale()), flush=True)
def wrapped(holder, *a, **k):
    pos("before")
    print("children eyes", [c.name for c in holder.children_recursive if c.type == "MESH" and "_eye" in c.name])
    orig(holder, *a, **k)
    pos("after")
home.seat_eyes = wrapped
_ac = home.arms_on_table
def ac(h):
    pos("before arms")
    r = _ac(h)
    pos("after arms")
    return r
home.arms_on_table = ac
home.build(cast=True)
pos("end")
