"""What the standing figure is made of: objects, modifiers, bones of the right hand, the phone."""
import sys, time
R = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0] = [R + "/../../noir-kit", R, R + "/stages"]
import bpy, setkit as sk, cast_link
from mathutils import Vector
sk.reset(); t = time.time()
who = cast_link.place("parent", "stand", turn_deg=-8.0)
print("placed %.1f s" % (time.time() - t))
for o in who.objects:
    P = [o.matrix_world @ Vector(c) for c in o.bound_box]
    print(o.name, o.type, "parent", o.parent.name if o.parent else None, o.parent_type, o.parent_bone,
          "mods", [(m.type, m.name) for m in getattr(o, "modifiers", [])],
          "verts", len(o.data.vertices) if o.type == "MESH" else "",
          "groups", len(o.vertex_groups) if o.type == "MESH" else "",
          "shape keys", bool(getattr(o.data, "shape_keys", None)) if o.data else "",
          "mats", [s.material.name for s in o.material_slots if s.material],
          "bb", [round(min(p[i] for p in P), 3) for i in range(3)], [round(max(p[i] for p in P), 3) for i in range(3)])
arm = [o for o in who.objects if o.type == "ARMATURE"]
for a in arm:
    print("ARM", a.name, len(a.pose.bones), "matrix", [round(v, 3) for r in a.matrix_world for v in r])
    for b in a.pose.bones:
        if b.name.endswith("_r") and any(k in b.name for k in ("hand", "thumb", "index", "middle", "ring", "pinky", "lowerarm")):
            print("  ", b.name, "head", [round(v, 4) for v in a.matrix_world @ b.head], "tail", [round(v, 4) for v in a.matrix_world @ b.tail])
c, n, size = who.screen_world()
print("PHONE", [round(v, 4) for v in c], "normal", [round(v, 3) for v in n], size, who.phones[0].parent, who.phones[0].parent_bone)
print([list(map(lambda v: round(v, 4), who.phones[0].matrix_world.col[i][:3])) for i in range(4)])
