"""The bedclothes of plain_room, settled by Blender's own cloth: a duvet let down on the mattress, two pillows filled and laid at
the head. Run once; the result is kept beside this file as plain_room_cloth.npz and only read by the stage.

    heavy <bpy python> -I scenes/stages/plain_room_cloth.py

Bed frame: x from the head (0) to the foot (1.90), y across (-0.675 .. 0.675), z up from the floor; mattress top at 0.52.
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import drive_night_geo as g  # noqa: E402

OUT = os.path.join(HERE, "plain_room_cloth.npz")
TOP, LEN, WID = 0.52, 1.90, 1.35


def mattress(name, x0, x1, y0, y1, z0, z1, r, n=(40, 30), sag=0.0):
    """A soft-edged block as one closed skin: also what the duvet falls on."""
    a = np.linspace(0, 2 * math.pi, 120, endpoint=False)
    sg = lambda v, e: np.sign(v) * np.abs(v) ** e
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    rings = []
    for q in np.linspace(0, 1, 8):
        t = -math.pi / 2 + q * math.pi / 2
        rings.append((1 - (r - r * math.cos(t)) / hy, z0 + r + r * math.sin(t)))
    for q in np.linspace(0, 1, 8):
        t = q * math.pi / 2
        rings.append((1 - (r - r * math.cos(t)) / hy, z1 - r + r * math.sin(t)))
    top = np.linspace(rings[-1][0], 0.0, 26)[1:]
    rings += [(k, z1) for k in top]
    V = []
    for k, z in rings:
        X = cx + (hx - hy * (1 - k)) * sg(np.cos(a), 0.16) if k > 0.5 else cx + (hx - hy * 0.5) * (k / 0.5) * sg(np.cos(a), 0.16)
        Y = cy + hy * k * sg(np.sin(a), 0.16)
        V.append(np.stack([X, Y, np.full(a.shape, z)], 1))
    V = np.transpose(np.array(V), (1, 0, 2)).reshape(-1, 3)
    return g.obj(name, g.mesh(name, V, g.grid_quads(120, len(rings), True), mats=bpy.data.materials.new(name), shade=True))


def solid(o, outer=0.006, friction=12.0):
    o.modifiers.new("col", "COLLISION")
    o.collision.thickness_outer = outer
    o.collision.thickness_inner = 0.05
    o.collision.cloth_friction = friction
    o.collision.damping = 0.6


def run(frames, told):
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, frames
    t = time.time()
    for f in range(1, frames + 1):
        sc.frame_set(f)
        if f % 20 == 0:
            print(f"  {told} frame {f} {time.time() - t:.0f} s", flush=True)


def read(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = e.to_mesh()
    V = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
    e.to_mesh_clear()
    return V


def cloth(o, mass, tension, bend, frames, self_d=0.010, pressure=None, air=2.0, quality=10, damp=12.0):
    m = o.modifiers.new("cloth", "CLOTH")
    s, c = m.settings, m.collision_settings
    s.quality, s.mass, s.air_damping = quality, mass, air
    s.bending_model = "ANGULAR"
    s.tension_stiffness = s.compression_stiffness = tension
    s.shear_stiffness, s.bending_stiffness = tension * 0.4, bend
    s.tension_damping = s.compression_damping = s.shear_damping = damp
    s.bending_damping = 0.8
    if pressure is not None:
        s.use_pressure, s.uniform_pressure_force = True, pressure
    c.use_collision, c.distance_min, c.collision_quality = True, 0.006, 5
    c.use_self_collision, c.self_distance_min, c.self_friction = self_d > 0, self_d, 8.0
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    return m


def duvet():
    """2.0 x 1.98 m, pulled up to the pillows, falling the same on both sides as a made bed does, not quite straight."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    b = mattress("base", 0.0, LEN, -WID / 2, WID / 2, 0.06, 0.30, 0.02)
    m = mattress("mat", 0.0, LEN, -WID / 2, WID / 2, 0.30, TOP, 0.06)
    solid(b)
    solid(m)
    fl = g.obj("floor", g.mesh("floor", [(-3, -3, 0), (5, -3, 0), (5, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)], mats=bpy.data.materials.new("f")))
    solid(fl)
    n = (68, 70)                                                                          # coarse: the stage subdivides it
    u, v = np.linspace(0, 1, n[0]), np.linspace(0, 1, n[1])
    U, Vv = np.meshgrid(u, v, indexing="ij")
    X = 0.30 + U * 1.98
    Y = -1.02 + Vv * 2.04
    N = g.Noise(5)
    yaw = math.radians(1.1)
    X, Y = X * math.cos(yaw) - Y * math.sin(yaw), X * math.sin(yaw) + Y * math.cos(yaw)
    Z = TOP + 0.055 + 0.050 * N.fbm(X * 1.7, Y * 1.7, 3) + 0.030 * np.exp(-((U - 0.05) / 0.06) ** 2)
    o = g.obj("duvet", g.mesh("duvet", np.stack([X, Y, Z], -1).reshape(-1, 3), g.grid_quads(*n), mats=bpy.data.materials.new("d")))
    F = 76
    cloth(o, 0.55, 16.0, 3.2, F, self_d=0.0, air=1.2, quality=5)
    run(F, "duvet")
    return read(o).reshape(*n, 3)


def pillow(seed, press):
    """0.72 x 0.46 m: two sheets sewn together and filled, dropped on the mattress."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fl = g.obj("bed", g.mesh("bed", [(-3, -3, TOP), (3, -3, TOP), (3, 3, TOP), (-3, 3, TOP)], [(0, 1, 2, 3)], mats=bpy.data.materials.new("f")))
    solid(fl, 0.004)
    nx, ny = 30, 46
    N = g.Noise(seed)
    xs, ys = np.linspace(-0.235, 0.235, nx), np.linspace(-0.365, 0.365, ny)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    e = np.minimum(1, np.minimum(0.235 - np.abs(X), 0.365 - np.abs(Y)) / 0.05)
    top = np.stack([X, Y, TOP + 0.03 + 0.010 * e + 0.004 * N.fbm(X * 9, Y * 9, 2) * e], -1).reshape(-1, 3)
    bot = np.stack([X, Y, TOP + 0.03 - 0.010 * e], -1).reshape(-1, 3)
    idx_t = np.arange(nx * ny).reshape(nx, ny)
    rim = np.zeros((nx, ny), bool)
    rim[0] = rim[-1] = True
    rim[:, 0] = rim[:, -1] = True
    idx_b = np.full((nx, ny), -1)
    idx_b[rim] = idx_t[rim]
    idx_b[~rim] = nx * ny + np.arange((~rim).sum())
    V = np.concatenate([top, bot[~rim.ravel()]])
    q = lambda I: np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
    Q = np.concatenate([q(idx_t), q(idx_b)[:, ::-1]])
    o = g.obj("pillow", g.mesh("pillow", V, Q, mats=bpy.data.materials.new("p"), shade=True))
    F = 50
    cloth(o, 0.35, 12.0, 0.35, F, self_d=0.0, pressure=press, air=3.0, quality=6, damp=18.0)
    run(F, "pillow")
    return read(o), Q


if __name__ == "__main__":
    t0 = time.time()
    d = duvet()
    p1, q1 = pillow(3, 2.6)
    p2, q2 = pillow(8, 2.2)
    np.savez_compressed(OUT, duvet=d.astype(np.float32), p1=p1.astype(np.float32), q1=q1.astype(np.int32), p2=p2.astype(np.float32), q2=q2.astype(np.int32))
    print(f"CLOTH kept {OUT} in {time.time() - t0:.0f} s; duvet z {d[..., 2].min():.3f}..{d[..., 2].max():.3f}, pillows {np.ptp(p1[:, 2]):.3f} {np.ptp(p2[:, 2]):.3f}", flush=True)
