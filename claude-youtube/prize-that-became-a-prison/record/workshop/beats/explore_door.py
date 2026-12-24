import os, sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/anim_tests")
import common as C
import bpy
from mathutils import Vector, Matrix
import numpy as np
mod = C.stage("detention_corridor", cast=False)
import detention_corridor_set as st
xf, turn = st.door_xf(*st.CLOSE)
base = xf((0, 0, 0))
R = Matrix.Rotation(turn, 3, "Z")
Ri = R.inverted()
hold = [o for o in bpy.data.objects if o.type == "EMPTY" and (o.location - base).length < 1e-3]
print("HOLDERS", [(o.name, [c.name for c in o.children_recursive]) for o in hold])
for h in hold:
    for ob in h.children_recursive:
        if ob.type != "MESH":
            continue
        mw = ob.matrix_world
        pts = np.array([tuple(Ri @ ((mw @ v.co) - base)) for v in ob.data.vertices])
        print("MESH", ob.name, ob.data.name, ob.data.users, len(pts), "x", pts[:, 0].min(), pts[:, 0].max(),
              "y", pts[:, 1].min(), pts[:, 1].max(), "z", pts[:, 2].min(), pts[:, 2].max())
        front = pts[pts[:, 0] > 0.2]
        print("front verts y range", front[:, 1].min(), front[:, 1].max())
        for x0 in np.arange(-0.15, 0.36, 0.02):
            sel = pts[(pts[:, 0] >= x0) & (pts[:, 0] < x0 + 0.02)]
            if len(sel):
                print(f"  x {x0:+.2f}: n {len(sel):6d} y {sel[:,1].min():+.3f}..{sel[:,1].max():+.3f} z {sel[:,2].min():.3f}..{sel[:,2].max():.3f}")
        # y distribution of verts at the front x>0.28
        fr = pts[pts[:, 0] > 0.28]
        hist, edges = np.histogram(fr[:, 1], bins=np.arange(-0.6, 0.61, 0.025))
        print("  front y hist", list(zip([round(e, 3) for e in edges[:-1]], hist.tolist())))
        hist, edges = np.histogram(pts[(pts[:, 0] > 0.15) & (pts[:, 2] > 0.3) & (pts[:, 2] < 2.0)][:, 1], bins=np.arange(-0.6, 0.61, 0.025))
        print("  mid y hist", list(zip([round(e, 3) for e in edges[:-1]], hist.tolist())))
        hist, edges = np.histogram(pts[(pts[:, 0] > 0.15)][:, 2], bins=np.arange(-0.05, 2.2, 0.05))
        print("  z hist", list(zip([round(e, 3) for e in edges[:-1]], hist.tolist())))
names = sorted(o.name for o in bpy.data.objects if o.name.startswith("cd3_"))
print("CD3", names)
print("LIGHTS near door", [n for n, o in st.LIGHTS.items() if (o.location - base).length < 2.5])
print("PARTS", list(st.PARTS))
print("CAM door", mod.CAMERAS["door"])
