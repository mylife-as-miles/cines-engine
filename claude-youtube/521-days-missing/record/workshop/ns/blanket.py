# the blanket on the back seat, draped once by the cloth solver over a plain stand-in (no person's shape), saved as a small mesh
import bpy, math, sys, time
import numpy as np
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection
def add(name, V, F, scale=None):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.shade_smooth()
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
import bmesh
def ell(name, c, r, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1.0)
    M = Matrix.Translation(c) @ __import__('mathutils').Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*r, 1))
    bm.transform(M); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def cap(name, a, b, r):
    a, b = Vector(a), Vector(b); d = b - a
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r)
    q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for v in bm.verts:
        v.co.z += d.length / 2 if v.co.z > 0 else -d.length / 2
    bm.transform(Matrix.Translation((a + b) / 2) @ q); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def box(name, x0, x1, y0, y1, z0, z1):
    V = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    return add(name, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
Y = -0.27
body = [ell('head', (-0.565, Y - 0.035, 1.205), (0.095, 0.080, 0.118), (0.16, 0.22, 0)), cap('neck', (-0.60, Y - 0.01, 1.03), (-0.575, Y - 0.03, 1.15), 0.050),
        cap('shoulders', (-0.62, Y - 0.145, 1.025), (-0.62, Y + 0.150, 1.040), 0.066), ell('torso', (-0.62, Y, 0.86), (0.125, 0.185, 0.27)),
        cap('arm_l', (-0.61, Y + 0.185, 1.00), (-0.50, Y + 0.225, 0.78), 0.050), cap('arm_r', (-0.61, Y - 0.180, 0.985), (-0.50, Y - 0.215, 0.77), 0.050),
        ell('lap', (-0.40, Y, 0.66), (0.24, 0.20, 0.11)), box('back', -1.04, -0.815, -0.70, 0.70, 0.3, 0.985), box('cushion', -0.95, -0.25, -0.70, 0.70, 0.3, 0.56),
        box('side', -1.0, 0.2, -0.86, -0.72, 0.3, 1.40)]
for o in body:
    o.modifiers.new('c', 'COLLISION')
    o.collision.thickness_outer = 0.008
    o.collision.cloth_friction = 22.0
nu, nv = 84, 76
W, D = 1.30, 1.12
u = np.linspace(-W / 2, W / 2, nu); v = np.linspace(-D / 2, D / 2, nv)
a = math.radians(9)
UU, VV = np.meshgrid(u, v, indexing='ij')
rng = np.random.default_rng(3)
X = -0.555 + VV * math.cos(a) - UU * math.sin(a)
YY = Y - 0.02 + VV * math.sin(a) + UU * math.cos(a)
Z = 1.375 + 0.004 * np.sin(UU * 21 + 1) * np.cos(VV * 17) + rng.normal(0, 0.0006, UU.shape)
V = np.stack([X, YY, Z], -1).reshape(-1, 3)
F = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]
o = add('blanket', V.tolist(), F)
vg = o.vertex_groups.new(name='pin')
o.shape_key_add(name='Basis'); k = o.shape_key_add(name='wrap')
for i in range(nu):
    for j in range(nv - 2, nv):
        if abs(u[i]) < 0.52:
            n = i * nv + j
            vg.add([n], 1.0, 'REPLACE')
            s = u[i] / 0.52
            k.data[n].co = Vector((-0.415 - 0.05 * abs(s) + 0.012 * math.sin(i * 1.3), Y + 0.17 * s, 0.965 - 0.10 * abs(s) + 0.01 * math.cos(i * 1.7)))
k.value = 0; k.keyframe_insert('value', frame=6); k.value = 1; k.keyframe_insert('value', frame=34)
m = o.modifiers.new('cloth', 'CLOTH')
s = m.settings
s.quality = 7; s.mass = 0.45; s.tension_stiffness = 22; s.compression_stiffness = 22; s.shear_stiffness = 8; s.bending_stiffness = 1.6
s.tension_damping = 8; s.compression_damping = 8; s.shear_damping = 8; s.bending_damping = 1.0; s.air_damping = 1.6
s.vertex_group_mass = 'pin'
c = m.collision_settings; c.collision_quality = 4; c.distance_min = 0.006; c.use_self_collision = True; c.self_distance_min = 0.006; c.friction = 12
END = 84
m.point_cache.frame_start, m.point_cache.frame_end = 1, END
sc.frame_start, sc.frame_end = 1, END
t = time.time()
for f in range(1, END + 1):
    sc.frame_set(f)
    if time.time() - t > 170: print('stopped at', f); break
print('sim', round(time.time() - t, 1), 's')
ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
P = np.empty(len(ev.data.vertices) * 3, np.float32); ev.data.vertices.foreach_get('co', P); P = P.reshape(nu, nv, 3)
print('z', P[..., 2].min(), P[..., 2].max(), 'x', P[..., 0].min(), P[..., 0].max(), 'y', P[..., 1].min(), P[..., 1].max())
np.savez_compressed(sys.argv[-1], P=P.astype(np.float32), u=u.astype(np.float32), v=v.astype(np.float32))
