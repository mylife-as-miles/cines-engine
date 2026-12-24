"""Ray-cast from the close camera through image points and report the tote UV and texel under each."""
import sys, runpy
argv = sys.argv
pts = [tuple(float(v) for v in p.split(",")) for p in argv[argv.index("--pts") + 1:]]
sys.argv = [argv[0], "--", "/dev/null", "--cam", "close", "--res", "640x360", "--samples", "1"]
import bpy
bpy.ops.render.render = lambda **kw: None  # skip the render; only build the scene
runpy.run_path("scenes/sf_props_pilot.py", run_name="__main__")
from bpy_extras.view3d_utils import region_2d_to_vector_3d
from mathutils import Vector
from mathutils.geometry import barycentric_transform
sc = bpy.context.scene
cam = sc.camera
dg = bpy.context.evaluated_depsgraph_get()
fr = cam.data.view_frame(scene=sc)  # tr, br, bl, tl in camera space
mw = cam.matrix_world
for (px, py) in pts:  # px, py in 0..1 from top-left
    tl, tr, bl = fr[3], fr[0], fr[2]
    p = tl + (tr - tl) * px + (bl - tl) * py
    d = (mw.to_3x3() @ p).normalized()
    hit, loc, nor, idx, ob, m = sc.ray_cast(dg, mw.translation, d)
    if not hit:
        print("MISS", px, py); continue
    me = ob.evaluated_get(dg).data
    poly = me.polygons[idx]
    inv = ob.matrix_world.inverted()
    lp = inv @ loc
    vs = [me.vertices[me.loops[li].vertex_index].co for li in poly.loop_indices]
    uvs = [me.uv_layers.active.data[li].uv for li in poly.loop_indices]
    uv = barycentric_transform(lp, vs[0], vs[1], vs[2], Vector((*uvs[0], 0)), Vector((*uvs[1], 0)), Vector((*uvs[2], 0)))
    print("HIT", ob.name, px, py, "uv", round(uv.x, 4), round(uv.y, 4), "texel", int(uv.x * 4096), int((1 - uv.y) * 4096))
