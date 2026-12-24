D="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/"
import os
def edit(f,reps):
    s=open(D+f).read()
    for a,b,*n in reps:
        c=s.count(a); want=n[0] if n else 1
        assert c==want,(f,c,a[:100]); s=s.replace(a,b)
    open(D+f+".tmp","w").write(s); compile(s,f,"exec"); os.replace(D+f+".tmp",D+f)
edit("house_exterior_veg.py",[
('def shrubs(name, plants, m, seed=1, lumps=(4, 7), sub=1, shape="sage", jitter=0.3):','def shrubs(name, plants, m, seed=1, lumps=(4, 7), sub=1, shape="sage", jitter=0.3, leaves=None):'),
('''    juniper: lumps stacked up a ragged cone. Every lump jittered per vertex, squashed and turned."""''','''    juniper: lumps stacked up a ragged cone. Every lump jittered per vertex, squashed and turned. leaves: (material,
    leaves per m2 of width squared, width factor per plant) covers the lumps, drawn in to a dark core, with small upright
    leaf sprigs, so a bush near a lens has an edge of leaves and light between them."""'''),
('''    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    F = (tf[None, :, :] + (np.arange(L) * k)[:, None, None]).reshape(-1, 3)
    ptone''','''    if leaves is not None:
        _leaves(name + "_leaves", P, own, np.stack([cx, cy, cz], 1), np.stack([lr * ex, lr, lr * sq], 1), rot, leaves, seed)
        X, Y, Z = cx[:, None] + (X - cx[:, None]) * 0.66, cy[:, None] + (Y - cy[:, None]) * 0.66, cz[:, None] + (Z - cz[:, None]) * 0.66
        Z = np.maximum(Z, P[own, 2][:, None] - 0.06)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    F = (tf[None, :, :] + (np.arange(L) * k)[:, None, None]).reshape(-1, 3)
    ptone'''),
('''def stones(name, pts, m, seed=1, sub=1):''','''def _leaves(name, P, own, C, R, rot, leaves, seed):
    """Leaf sprigs over the lumps (centres C, radii R, turned rot) of the plants P: each a narrow blade of two segments
    standing out from its lump and turning up."""
    m, density, wide = leaves
    rng = np.random.RandomState(seed + 500)
    W = P[own, 3]
    share = R[:, 0] * R[:, 1] / np.maximum(W * W * 0.075, 1e-6)
    wide = np.broadcast_to(np.asarray(wide, float), (len(P),))
    nb = np.maximum(12, density * W * W * share / 9.0 / np.maximum(wide[own], 1.0) ** 1.3).astype(int)
    o = np.repeat(np.arange(len(own)), nb)
    n = len(o)
    d = rng.normal(size=(n, 3))
    d[:, 2] = np.abs(d[:, 2]) * 0.9 - 0.25
    d /= np.linalg.norm(d, axis=1)[:, None]
    q = d * R[o] * rng.uniform(0.50, 0.96, n)[:, None]
    c, s = np.cos(rot[o]), np.sin(rot[o])
    b = C[o] + np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c, q[:, 2]], 1)
    out = np.stack([d[:, 0] * c - d[:, 1] * s, d[:, 0] * s + d[:, 1] * c, d[:, 2]], 1)
    t = out * 0.75 + rng.normal(0, 0.30, (n, 3))
    t[:, 2] += 0.75
    t /= np.linalg.norm(t, axis=1)[:, None]
    sz = np.clip(W[o], 0.45, 1.3)
    ln = rng.uniform(0.055, 0.135, n) * (0.55 + 0.45 * sz)
    side = np.cross(t, rng.normal(size=(n, 3)))
    side /= np.linalg.norm(side, axis=1)[:, None]
    w = (rng.uniform(0.0035, 0.0065, n) * wide[own][o])[:, None]
    bend = np.stack([out[:, 0], out[:, 1], np.full(n, 0.25)], 1) * (ln * rng.uniform(-0.05, 0.28, n))[:, None]
    mid = b + t * (ln * 0.55)[:, None]
    tip = b + t * ln[:, None] + bend
    V = np.stack([b - side * w * 0.6, b + side * w * 0.6, mid - side * w, mid + side * w, tip], 1)
    ok = np.minimum(V[:, :, 2].min(1), tip[:, 2]) > P[own, 2][o] - 0.02
    V = V[ok].astype(np.float32)
    n = len(V)
    i = (np.arange(n) * 5)[:, None]
    dep = np.linalg.norm(q[ok] / R[o][ok], axis=1)                          # inner leaves are darker and older
    hb = np.clip((dep - 0.5) / 0.46, 0, 1) * 0.35 + 0.08
    hv = np.stack([hb, hb, hb + 0.25, hb + 0.25, hb + 0.55], 1).ravel()
    tone = np.clip(rng.uniform(0.15, 0.85, len(P))[own][o][ok] + rng.normal(0, 0.16, n), 0, 1)
    mesh(name, V.reshape(-1, 3), [i + np.array([0, 1, 3, 2]), i + np.array([2, 3, 4])], m,
         {"h": hv.astype(np.float32), "tone": np.repeat(tone.astype(np.float32), 5)})


def stones(name, pts, m, seed=1, sub=1):'''),
('and the loose sprigs over a sagebrush, by its arguments','and loose straw on the ground, by its arguments'),
])
s=open(D+"house_exterior_set.py").read()
a=s.index("    # loose silver sprigs over the sagebrush near the cameras"); b=s.index("    # small stones: along both shoulders")
s=s[:a]+s[b:]
open(D+"house_exterior_set.py","w").write(s)
edit("house_exterior_set.py",[
('WORD_ARTICLES = ("THE ARTICLES", 0.54, (-16.2, -7.3), -40.0) ','WORD_ARTICLES = ("THE ARTICLES", 0.52, (-16.75, -7.25), -40.0)'),
('fence("fence_north_a", -14.0, -1.0, FENCE_N','fence("fence_north_a", -16.0, -3.5, FENCE_N'),
('''    """1 outside, 0 inside the narrow corridor from the basement window toward the road_far lens, so nothing tall
    stands between the far camera and the window's amber point (its line runs 0.3-0.8 m above the ground here)."""''','''    """1 outside, 0 inside the narrow corridors from the basement window toward the road_far lens and the wide lens, so
    nothing tall stands between them and the window's amber point (its line runs 0.3-0.8 m above the ground here)."""'''),
('''    d = np.array([far.CAM_XY[0] - cx, far.CAM_XY[1] - cy])
    d /= np.linalg.norm(d)
    dx, dy = np.asarray(x, float) - cx, np.asarray(y, float) - cy
    along = dx * d[0] + dy * d[1]
    lateral = np.abs(dx * d[1] - dy * d[0])
    return 1.0 - ((along > 0.25) & (along < d1) & (lateral < lat))
''','''    dx, dy = np.asarray(x, float) - cx, np.asarray(y, float) - cy
    out = np.ones(np.shape(dx))
    for eye, reach in ((far.CAM_XY, d1), (WIDE_EYE, 12.0)):
        d = np.array([eye[0] - cx, eye[1] - cy])
        d /= np.linalg.norm(d)
        along = dx * d[0] + dy * d[1]
        out = out * (1.0 - ((along > 0.25) & (along < reach) & (np.abs(dx * d[1] - dy * d[0]) < lat)))
    return out
'''),
('''M["sage"], seed=3, sub=2,
               lumps=(7, 11), jitter=0.4)''','''M["sage"], seed=3, sub=2,
               lumps=(7, 11), jitter=0.4, leaves=leafage(ax_, ay_))'''),
('''M["sage"], seed=7, sub=2,
               lumps=(7, 11), jitter=0.4)''','''M["sage"], seed=7, sub=2,
               lumps=(7, 11), jitter=0.4, leaves=leafage(bx_, by_))'''),
('''    # sagebrush, 20-30 % of the plants: irregular lumpy mounds, clustered
''','''    # sagebrush, 20-30 % of the plants: irregular mounds of small silver leaves, clustered; fewer, wider leaves far off
    def leafage(x, y):
        d = np.minimum(np.hypot(x - wide_cam[0], y - wide_cam[1]), np.hypot(x - 9.0, y - 3.6) + 6.0)
        return M["sprig"], 9000.0, np.clip(d / 9.0, 1.0, 5.0)

'''),
('''    # rabbitbrush: rounded domes''','''    # fallen straw and small stones on the bare dirt before the wide lens
    qx, qy = veg.scatter(rng, (-33.0, -5.0, -14.0, -ROAD_HW - SHOULDER + 0.6), 34.0,
                         lambda x, y: veg.smooth(17.0, 4.0, np.hypot(x - wide_cam[0], y - wide_cam[1])) * (0.25 + 0.75 * clump(x * 2.3, y * 2.3)))
    veg.bunchgrass("straw_south", pts(qx, qy), M["cheat"], scale=(0.6, 1.3), blades=(4, 9), height=(0.05, 0.13), heads=0.2, spread=4.0,
                   lean=3.2, seed=37)
    qx, qy = veg.scatter(rng, (-33.0, -5.0, -14.0, -ROAD_HW - SHOULDER), 16.0,
                         lambda x, y: veg.smooth(18.0, 3.0, np.hypot(x - wide_cam[0], y - wide_cam[1])))
    veg.stones("pebbles_south", np.column_stack([qx, qy, ground_z(qx, qy) + 0.003, 0.012 + 0.05 * rng.uniform(0, 1, len(qx)) ** 3]),
               M["stone"], seed=22)

    # rabbitbrush: rounded domes'''),
])
edit("house_exterior_mats.py",[
('M["rabbit_far"] = shrub("rabbitbrush far", (0.30, 0.225, 0.055), (0.66, 0.44, 0.085)','M["rabbit_far"] = shrub("rabbitbrush far", (0.25, 0.200, 0.080), (0.47, 0.350, 0.130)'),
# the night sky: brighter toward the hills, moonlit cloud
('ramp=[(0, (0.0522, 0.159, 0.2413)), (0.03, (0.0395, 0.1136, 0.2086)), (0.1, (0.0242, 0.0694, 0.1371)), (0.24, (0.014, 0.041, 0.0866)), (0.48, (0.008, 0.0232, 0.0542))',
 'ramp=[(0, (0.088, 0.246, 0.352)), (0.03, (0.063, 0.180, 0.302)), (0.1, (0.036, 0.103, 0.196)), (0.24, (0.0185, 0.054, 0.113)), (0.48, (0.0095, 0.0275, 0.064))'),
('low=((0.0852, 0.2526, 0.3385), 0.035, 0.25, 0.25)','low=((0.140, 0.360, 0.445), 0.040, 0.25, 0.30)'),
('streaks=dict(k=0.42, scale=1.0, lo=0.48, hi=0.78, rgb=(0.1323, 0.3367, 0.5647)','streaks=dict(k=0.50, scale=1.0, lo=0.47, hi=0.76, rgb=(0.200, 0.470, 0.760)'),
('heaps=dict(k=0.9, scale=3.4, flat=3.2, lo=0.56, hi=0.68, lit=(0.1787, 0.4817, 0.788)','heaps=dict(k=0.92, scale=3.4, flat=3.2, lo=0.535, hi=0.66, lit=(0.520, 1.020, 1.420)'),
('heaps=dict(k=0.8, scale=13, flat=3.6, lo=0.55, hi=0.67, lit=(0.1787, 0.4817, 0.788)','heaps=dict(k=0.9, scale=13, flat=3.6, lo=0.535, hi=0.655, lit=(0.520, 1.020, 1.420)'),
('ramp=[(0, (0.0619, 0.193, 0.2926)), (0.012, (0.0467, 0.1327, 0.2266)), (0.04, (0.0279, 0.0801, 0.1615))','ramp=[(0, (0.088, 0.250, 0.360)), (0.012, (0.063, 0.172, 0.282)), (0.04, (0.034, 0.096, 0.186))'),
('dome=((0.01, 0.036, 0.082), (0.016, 0.05, 0.085), (0.012, 0.012, 0.012))','dome=((0.014, 0.052, 0.122), (0.022, 0.070, 0.124), (0.014, 0.014, 0.015))',2),
])
edit("house_exterior.py",[
('SUN_W, SUN_RGB, SUN_ANGLE = 6.6, (1.0, 0.655, 0.335), 0.9','SUN_W, SUN_RGB, SUN_ANGLE = 6.4, (1.0, 0.705, 0.405), 0.9'),
('MOON_W, MOON_RGB, MOON_ANGLE = 1.30, (0.90, 0.95, 1.0), 1.4','MOON_W, MOON_RGB, MOON_ANGLE = 2.30, (0.65, 0.81, 1.0), 1.4'),
('"wide": 2.0}','"wide": 6.0}'),
])
