import bpy, sys, math
from mathutils import Vector, Matrix
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1], load_ui=False)
case = bpy.data.objects["dawn-suitcase"]
print("case holder", tuple(case.location), math.degrees(case.rotation_euler.z), tuple(case.scale))
inv = case.matrix_world.inverted()
for o in case.children_recursive:
    if o.type == "MESH":
        pts = [inv @ (o.matrix_world @ v.co) for v in o.data.vertices]
        lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
        print("  mesh", o.name, "parent", o.parent.name, "n", len(pts), "lo", tuple(round(v,3) for v in lo), "hi", tuple(round(v,3) for v in hi))
        if len(pts) > 1000:
            top = [p for p in pts if p.z > hi.z - 0.03]
            print("   top verts x range", round(min(p.x for p in top),3), round(max(p.x for p in top),3), "y", round(min(p.y for p in top),3), round(max(p.y for p in top),3))
            low = sorted(pts, key=lambda p: p.z)[:400]
            # cluster lowest points into wheels by quadrant
            for sx in (-1, 1):
                for sy in (-1, 1):
                    q = [p for p in low if (p.x > 0) == (sx > 0) and (p.y > 0) == (sy > 0)]
                    if q:
                        c = sum(q, Vector()) / len(q)
                        print("   wheel quad", sx, sy, len(q), tuple(round(v,3) for v in c), "minz", round(min(p.z for p in q),4))
    else:
        print("  child", o.name, o.type)
for o in bpy.data.objects:
    if o.name.startswith("case grip rail"):
        print("rail", o.name, "parent", o.parent.name if o.parent else None, tuple(round(v,3) for v in o.matrix_world.translation), tuple(round(v,3) for v in o.dimensions))
duf = bpy.data.objects["extra-bag-closed"]
inv = duf.matrix_world.inverted()
for o in duf.children_recursive:
    if o.type == "MESH":
        pts = [inv @ (o.matrix_world @ v.co) for v in o.data.vertices]
        lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
        print("duffel mesh", o.name, "lo", tuple(round(v,3) for v in lo), "hi", tuple(round(v,3) for v in hi), "scale", tuple(round(v,3) for v in duf.scale))
d = bpy.data.objects["Dawn"]; rig = bpy.data.objects[d["rig"]]
pb = rig.pose.bones
for b in pb: b.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
for n in ("foot_ik.L", "toe_ik.L", "ORG-heel.02.L", "thigh_ik.L", "MCH-shin_ik.L", "torso", "upper_arm_fk.R", "forearm_fk.R", "hand_fk.R", "DEF-foot.L", "DEF-toe.L"):
    b = pb[n]
    print("rest", n, "head", tuple(round(v,3) for v in b.head), "tail", tuple(round(v,3) for v in b.tail), "len", round(b.length,3))
print("thigh len", round((pb["MCH-shin_ik.L"].head - pb["thigh_ik.L"].head).length, 4), "shin", round((pb["foot_ik.L"].head - pb["MCH-shin_ik.L"].head).length, 4))
# shoe sole points in armature space at rest
shoe = bpy.data.objects["Dawn_shoes04"]
for m in shoe.modifiers: m.show_viewport = (m.type == "ARMATURE")
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
ev = shoe.evaluated_get(dg); me = ev.to_mesh()
ainv = rig.matrix_world.inverted()
pts = [ainv @ (ev.matrix_world @ v.co) for v in me.vertices]
L = [p for p in pts if p.x > 0]
print("shoe L n", len(L), "minz", round(min(p.z for p in L),4), "y range", round(min(p.y for p in L),3), round(max(p.y for p in L),3))
heel = max(L, key=lambda p: p.y - 3*p.z); toe = min(L, key=lambda p: p.y + 3*p.z)
print("heel pt", tuple(round(v,3) for v in heel), "toe pt", tuple(round(v,3) for v in toe))
sole = [p for p in L if p.z < min(q.z for q in L) + 0.004]
print("sole y range", round(min(p.y for p in sole),3), round(max(p.y for p in sole),3))
