import fcntl, os, sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
lock = open("/tmp/cines_render.lock", "w")
fcntl.flock(lock, fcntl.LOCK_EX)
import bpy, bmesh
from mathutils import Vector
import setkit as sk, props, cast as castkit
sk.reset()
h = props.load("gate-seating", size=2.4, axis="long", loc=(0, 0, 0))
print("DIMS", h["dims"])
for o in h.children_recursive:
    if o.type != "MESH":
        continue
    me = o.data
    print("MESH", o.name, len(me.vertices), len(me.polygons), [s.material.name for s in o.material_slots])
    for s in o.material_slots:
        m = s.material
        for n in m.node_tree.nodes:
            print("   node", n.type, n.name, [ (l.from_node.type, l.to_socket.name) for l in n.outputs[0].links] if n.outputs else "")
            if n.type == "TEX_IMAGE" and n.image:
                print("      img", n.image.name, n.image.size[:])
    # normals histogram in world space
    mw = o.matrix_world
    bins = {}
    for p in me.polygons:
        nw = (mw.to_3x3() @ p.normal).normalized()
        key = (round(nw.x, 1), round(nw.y, 1), round(nw.z, 1))
        bins[key] = bins.get(key, 0) + p.area
    top = sorted(bins.items(), key=lambda kv: -kv[1])[:14]
    print("  normal bins (area, local units):", [(k, round(v, 4)) for k, v in top])
    pts = [mw @ v.co for v in me.vertices]
    print("  bbox", [round(min(p[i] for p in pts), 3) for i in range(3)], [round(max(p[i] for p in pts), 3) for i in range(3)])
    # height histogram of the vertices
    import collections
    hz = collections.Counter(round((mw @ v.co).z, 2) for v in me.vertices)
    print("  z hist", sorted(hz.items())[:: max(1, len(hz) // 40)])
    hy = collections.Counter(round((mw @ v.co).y, 2) for v in me.vertices)
    print("  y hist", sorted(hy.items())[:: max(1, len(hy) // 40)])
    print("  uv layers", [l.name for l in me.uv_layers])

d = castkit.person("Dawn", gender=0.0, height_cm=168, age=0.45, hair="bun")
castkit.dress(d, ["female_elegantsuit01", "female_casualsuit01", "shoes01"])
for it in ("female_elegantsuit01", "female_casualsuit01", "shoes01"):
    ob = bpy.data.objects[f"Dawn_{it}"]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    seen = set()
    parts = []
    for v in bm.verts:
        if v.index in seen:
            continue
        stack = [v]
        comp = []
        seen.add(v.index)
        while stack:
            x = stack.pop()
            comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen:
                    seen.add(y.index)
                    stack.append(y)
        mw = ob.matrix_world
        zs = [(mw @ c.co).z for c in comp]
        parts.append((len(comp), round(min(zs), 3), round(max(zs), 3)))
    print("CLOTH", it, "verts", len(bm.verts), "parts", sorted(parts, key=lambda p: -p[0])[:12],
          "mats", [s.material.name for s in ob.material_slots], "mods", [m.type for m in ob.modifiers])
    bm.free()
body = bpy.data.objects[d["body"]]
print("BODY mods", [(m.type, m.name) for m in body.modifiers])
