import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
import setkit as sk
import props
for name, size, axis in [("kitchen-table", 0.76, "z"), ("dining-chair", 0.95, "z"), ("dining-table", 1.8, "long"), ("laptop", 0.33, "long")]:
    sk.reset()
    h = props.load(name, size, axis)
    bpy.context.view_layer.update()
    meshes = [o for o in h.children_recursive if o.type == "MESH"]
    pts = []
    for o in meshes:
        mw = o.matrix_world
        pts += [mw @ v.co for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    print("PROP", name, "dims", h["dims"], "lo", tuple(round(x,3) for x in lo), "hi", tuple(round(x,3) for x in hi), "verts", len(pts), "meshes", len(meshes))
    # distribution: for slices in z, bbox in xy
    nz = 10
    for i in range(nz):
        z0 = lo.z + (hi.z-lo.z)*i/nz; z1 = lo.z + (hi.z-lo.z)*(i+1)/nz
        s = [p for p in pts if z0 <= p.z < z1]
        if s:
            print(f"   z {z0:.2f}-{z1:.2f}: n {len(s):6d} x {min(p.x for p in s):+.3f}..{max(p.x for p in s):+.3f} y {min(p.y for p in s):+.3f}..{max(p.y for p in s):+.3f} mean ({sum(p.x for p in s)/len(s):+.3f},{sum(p.y for p in s)/len(s):+.3f})")
    for o in meshes:
        for sl in o.material_slots:
            m = sl.material
            if not m: continue
            b = next((n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"), None)
            texs = [n.image.name + f" {n.image.size[0]}x{n.image.size[1]}" for n in m.node_tree.nodes if n.type=="TEX_IMAGE" and n.image]
            print("   mat", m.name, "rough", round(b.inputs["Roughness"].default_value,2) if b else None, "metal", round(b.inputs["Metallic"].default_value,2) if b else None, texs)
            # sample average colour of the base colour image
            for n in m.node_tree.nodes:
                if n.type=="TEX_IMAGE" and n.image:
                    px = n.image.pixels[:]
                    k = len(px)//4
                    step = max(1, k//5000)
                    r = sum(px[i*4] for i in range(0,k,step))/len(range(0,k,step)); g = sum(px[i*4+1] for i in range(0,k,step))/len(range(0,k,step)); bb = sum(px[i*4+2] for i in range(0,k,step))/len(range(0,k,step))
                    print("      img", n.image.name, n.image.colorspace_settings.name, "mean", round(r,3), round(g,3), round(bb,3), "->", [l.to_socket.name for l in n.outputs[0].links])
