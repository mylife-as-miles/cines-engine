import os, sys, time, math
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import courtroom as c, rigged
st = c.st
orig = c.solve_arm
def dbg(holder, k, side, wrist, twist):
    orig(holder, k, side, wrist, twist)
    rig = rigged.rig_of(holder); pb = rig.pose.bones; mw = rig.matrix_world
    S = mw @ pb[f"upper_arm_fk.{k}"].head
    a = (mw @ pb[f"upper_arm_fk.{k}"].tail - S).length
    b = (mw @ pb[f"forearm_fk.{k}"].tail - mw @ pb[f"forearm_fk.{k}"].head).length
    W = mw @ pb[f"hand_fk.{k}"].head
    hc = mw @ ((pb[f"hand_fk.{k}"].head + pb[f"hand_fk.{k}"].tail) / 2)
    pts = [p for p in c.body_points(holder, hc, 0.11) if abs(p.y - hc.y) < 0.1]
    print(f"  {k} tw {twist:+.0f} S {tuple(round(v,3) for v in S)} a {a:.3f} b {b:.3f} d {(wrist-S).length:.3f} target {tuple(round(v,3) for v in wrist)} wrist_actual {tuple(round(v,3) for v in W)} hc {tuple(round(v,3) for v in hc)} low {min(p.z for p in pts):.3f} n {len(pts)}")
c.solve_arm = dbg
h = c.dawn()
# shoulder height / head height
pts = c.body_points(h)
print("top of head", max(p.z for p in pts))
