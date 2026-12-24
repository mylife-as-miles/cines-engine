import importlib, os, sys
STAGES = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, os.path.dirname(STAGES)); sys.path.insert(0, STAGES)
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
mod = importlib.import_module("evidence_table")
mod.build(cast=False)
dg = bpy.context.evaluated_depsgraph_get()
for n in ["open_folder", "open_folder_tab", "sheet_b", "sheet_a", "pass_1", "pass_2", "passport_back", "passport_pages", "passport_front",
          "letter", "photo_1", "photo_2", "photo_3", "envelope", "envelope_bottom", "envelope_flap", "receipt", "receipt_c4", "mug", "pen", "highlighter", "clip_a", "passport_c2_front"]:
    o = bpy.data.objects.get(n)
    if not o: print("missing", n); continue
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    ps = [o.matrix_world @ v.co for v in me.vertices]
    z0, z1 = min(p.z for p in ps) - mod.TOP, max(p.z for p in ps) - mod.TOP
    print(f"{n:18s} verts {len(ps):6d} z {z0*1000:+7.2f}..{z1*1000:+7.2f} mm  x {min(p.x for p in ps):+.3f}..{max(p.x for p in ps):+.3f} y {min(p.y for p in ps):+.3f}..{max(p.y for p in ps):+.3f}")
    ev.to_mesh_clear()
