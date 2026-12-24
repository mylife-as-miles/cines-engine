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
w0, w1 = mw @ pb["hand_fk.L"].head, mw @ pb["hand_fk.L"].tail
pts = [p for p in c.body_points(h) if abs(p.x - (w0.x + w1.x) / 2) < 0.075 and w0.y - 0.03 < p.y < w1.y + 0.12 and 0.95 < p.z < w0.z + 0.04]
ax = (w0.x + w1.x) / 2
print("wrist", tuple(round(v,3) for v in w0), "knuckle", tuple(round(v,3) for v in w1))
for lo, hi in ((-0.075, -0.045), (-0.045, -0.015), (-0.015, 0.015), (0.015, 0.045), (0.045, 0.075)):
    for ylo, yhi in ((w0.y - 0.03, w0.y + 0.04), (w0.y + 0.04, w1.y), (w1.y, w1.y + 0.05), (w1.y + 0.05, w1.y + 0.12)):
        sel = [p.z for p in pts if lo <= p.x - ax < hi and ylo <= p.y < yhi]
        if sel:
            print(f"dx {lo:+.3f}..{hi:+.3f} y {ylo:.3f}..{yhi:.3f}: n {len(sel):4d} zmin {min(sel):.3f} zmax {max(sel):.3f}")
for t in ("thumb.01_master.L", "thumb.01.L"):
    b = pb.get(t)
    if b: print(t, tuple(round(v,3) for v in (mw @ b.head)), tuple(round(v,3) for v in (mw @ b.tail)))
b = pb["ORG-thumb.03.L"]; print("thumb tip", tuple(round(v,3) for v in (mw @ b.tail)))
b = pb["ORG-f_middle.03.L"]; print("middle tip", tuple(round(v,3) for v in (mw @ b.tail)))
b = pb["ORG-f_index.03.L"]; print("index tip", tuple(round(v,3) for v in (mw @ b.tail)))
