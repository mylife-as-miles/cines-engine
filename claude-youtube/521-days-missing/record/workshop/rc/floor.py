import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
dg=bpy.context.evaluated_depsgraph_get()
import numpy as np
for o in bpy.data.objects:
    if o.type!='MESH' or o.hide_render: continue
    e=o.evaluated_get(dg); m=e.to_mesh(); n=len(m.vertices)
    if not n: continue
    v=np.empty(n*3,'f'); m.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(o.matrix_world); w=v@M[:3,:3].T+M[:3,3]
    print(f"{o.name:32s} z {w[:,2].min():.3f} .. {w[:,2].max():.3f}  y {w[:,1].min():.2f}..{w[:,1].max():.2f}")
