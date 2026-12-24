"""Dry build of the departure gate stage (no render): catches errors, prints the seated solve and object counts."""
import sys
import time

ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, ROOT + "/../../noir-kit")
sys.path.insert(0, ROOT)
sys.path.insert(0, ROOT + "/stages")
import bpy  # noqa: E402

import setkit as sk  # noqa: E402

t0 = time.time()
sk.reset()
import departure_gate as dg  # noqa: E402

dg.build(cast="--nocast" not in sys.argv)
print(f"DRY build {time.time() - t0:.1f} s, objects {len(bpy.data.objects)}, lights {len(dg.st.LIGHTS)}")
rig = bpy.data.objects.get("Dawn_rig")
if rig:
    print("DRY leg bones:", [b.name for b in rig.pose.bones if "thigh" in b.name or "shin" in b.name or "foot" in b.name][:30])
    p = rig.pose.bones.get("thigh_parent.L")
    print("DRY thigh_parent props:", list(p.keys()) if p else None)
