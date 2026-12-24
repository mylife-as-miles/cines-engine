import os, sys, time, math
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import courtroom as c, rigged
h = c.dawn()
rig = rigged.rig_of(h); pb = rig.pose.bones; mw = rig.matrix_world
def stats():
    w0, w1 = mw @ pb["hand_fk.L"].head, mw @ pb["hand_fk.L"].tail
    ax = (w0.x + w1.x) / 2
    pts = [p for p in c.body_points(h) if abs(p.x - ax) < 0.045 and w0.y - 0.03 < p.y < w1.y + 0.12 and 0.95 < p.z < w0.z + 0.04]
    heel = min(p.z for p in pts if p.y < w0.y + 0.05)
    palm = min(p.z for p in pts if w0.y + 0.05 <= p.y < w1.y)
    fing = min(p.z for p in pts if p.y >= w1.y)
    return heel, palm, fing
for fingers in (6, 14):
    for pitch in (0.1, 0.3, 0.5):
        c.HAND_PITCH = pitch
        pose = dict(c.POSE); pose["fingers"] = fingers
        # re-pose fingers only
        import math as m
        for k in ("L", "R"):
            for f in ("f_index", "f_middle", "f_ring", "f_pinky"):
                b = pb.get(f"{f}.01_master.{k}")
                if b: b.rotation_euler.x = m.radians(fingers)
        c.hands_on_ledge(h)
        hl, pl, fg = stats()
        print(f"SWEEP fingers {fingers} pitch {pitch}: heel {hl - 1.1:+.3f} palm {pl - 1.1:+.3f} fingers {fg - 1.1:+.3f}")
