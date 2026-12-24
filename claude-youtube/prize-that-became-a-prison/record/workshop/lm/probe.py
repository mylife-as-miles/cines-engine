import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
import setkit as sk, props
sk.reset()
for name, size, axis in [("handbag-tote",0.35,"long"),("handbag-satchel",0.30,"long"),("handbag-shoulder",0.32,"long"),("extra-bag-closed",0.75,"long")]:
    h = props.load(name, size=size, axis=axis)
    ms = [o for o in h.children_recursive if o.type=="MESH"]
    nf = sum(len(o.data.polygons) for o in ms)
    mats = set(s.material.name for o in ms for s in o.material_slots if s.material)
    print("PROBE", name, "meshes", len(ms), "faces", nf, "dims", h["dims"], "mats", mats)
    # images
    for m in mats:
        mm = bpy.data.materials[m]
        for n in mm.node_tree.nodes:
            if n.type=="TEX_IMAGE" and n.image:
                print("   img", n.image.name, n.image.size[:], n.label, [l.to_socket.name for l in n.outputs[0].links])
    # height profile: top vertices in world
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in ms for v in o.data.vertices]
    zmax = max(p.z for p in pts)
    top = [p for p in pts if p.z > zmax - 0.03]
    xs=[p.x for p in top]; ys=[p.y for p in top]
    print("   top band x", round(min(xs),3), round(max(xs),3), "y", round(min(ys),3), round(max(ys),3), "zmax", round(zmax,3))
    # vertical profile: how wide at various heights
    for frac in (0.1,0.3,0.5,0.7,0.85,0.95):
        z = zmax*frac
        band=[p for p in pts if abs(p.z-z)<0.01]
        if band:
            print("   z%.2f x[%.3f %.3f] y[%.3f %.3f]"%(z,min(p.x for p in band),max(p.x for p in band),min(p.y for p in band),max(p.y for p in band)))
    h.location=(5,5,5)
# save images
for im in bpy.data.images:
    if im.size[0]>0:
        im.filepath_raw = os.path.join(os.getcwd(), im.name.replace("/","_")+".png")
        im.file_format="PNG"
        try:
            im.save()
        except Exception as e:
            print("save fail", im.name, e)
