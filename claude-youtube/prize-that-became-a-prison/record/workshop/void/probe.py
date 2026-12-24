import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
import setkit as sk, props
sk.reset()
for name, size, axis in (("bunk-bed", 1.95, "long"), ("dawn-suitcase", 0.66, "z"), ("extra-bag-closed", 0.75, "long")):
    h = props.load(name, size=size, axis=axis)
    bpy.context.view_layer.update()
    meshes = [o for o in h.children_recursive if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    print("PROBE", name, h["dims"], tuple(round(v,3) for v in lo), tuple(round(v,3) for v in hi), len(meshes),
          [ (s.material.name if s.material else None) for o in meshes for s in o.material_slots],
          sum(len(o.data.polygons) for o in meshes))
    # where does the mass sit along x/y: centroid of vertices by quadrant (bunk ladder side)
    vs = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    import statistics
    print("PROBE centroid", tuple(round(statistics.mean(c), 3) for c in zip(*vs)))
    for o in [h] + list(h.children_recursive):
        o.location.z -= 0 
    h.location.x += 5 * len(name)
