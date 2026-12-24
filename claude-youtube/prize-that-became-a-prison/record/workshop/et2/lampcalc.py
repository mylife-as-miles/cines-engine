import math
def vec(a, b): return (b[0]-a[0], b[1]-a[1], b[2]-a[2])
def norm(v): l = math.sqrt(sum(c*c for c in v)); return tuple(c/l for c in v), l
def dot(a, b): return sum(x*y for x, y in zip(a, b))
HALF, BLEND = math.radians(37.5), 0.55
def spot(cosang):
    c0 = math.cos(HALF); t = (cosang - c0) / (BLEND * (1 - c0)); t = max(0, min(1, t)); return t*t*(3-2*t)
def lamp(bx, by, t):
    tr = math.radians(t)
    bulb = (bx - 0.072*math.sin(tr), by + 0.072*math.cos(tr), 0.408)
    ax, _ = norm((-0.68*math.sin(tr), 0.68*math.cos(tr), -0.73))
    return bulb, ax
def E(bulb, ax, p, n, k=1.0):
    l, d = norm(vec(p, bulb)); s = spot(dot(ax, tuple(-c for c in l)))
    return k * s * max(0, dot(n, l)) / (d*d)
def cam_angles(cam, aim, p):
    v, _ = norm(vec(cam, aim)); q, _ = norm(vec(cam, p))
    # horizontal & vertical angle off the view axis (camera roll-free approx)
    hv = math.atan2(v[1], v[0]); hq = math.atan2(q[1], q[0])
    dh = math.degrees((hq - hv + math.pi) % (2*math.pi) - math.pi)
    dv = math.degrees(math.asin(q[2]) - math.asin(v[2]))
    return dh, dv
def report(name, cam, aim, lens, bags, lampmark, k=1.0, shift=(0, 0)):
    bulb, ax = lamp(*lampmark)
    hh = math.degrees(math.atan(18/lens)); vv = math.degrees(math.atan(10.125/lens))
    cn, _ = norm(vec(aim, cam))
    out = []
    for nm, (x, y) in bags.items():
        x, y = x + shift[0], y + shift[1]
        n = (cn[0], cn[1], 0); n, _ = norm(n)
        p = (x + n[0]*0.07, y + n[1]*0.07, 0.13)
        out.append(f"{nm[:5]} {E(bulb, ax, p, n, k):.2f}")
    pool = E(bulb, ax, (bulb[0] + 0.38*ax[0]/math.hypot(ax[0], ax[1]), bulb[1] + 0.38*ax[1]/math.hypot(ax[0], ax[1]), 0), (0, 0, 1), k)
    a1 = cam_angles(cam, aim, bulb)
    base = (lampmark[0], lampmark[1], 0.0)
    a2 = cam_angles(cam, aim, base)
    print(f"{name}: lamp {lampmark} k {k}: bags {' | '.join(out)} | pool {pool:.2f} | bulb off-axis h {a1[0]:+.1f} v {a1[1]:+.1f} (frame +-{hh:.1f}/{vv:.1f}) base h {a2[0]:+.1f}")
BAGS = {"shoulder": (-0.375, 0.195), "satchel": (-0.06, 0.02), "tote": (0.255, -0.155)}
cam, aim = (-0.62, -1.10, 0.48), (-0.05, 0.02, 0.13)
report("old", cam, aim, 35, BAGS, (-0.75, -0.42, -57.0))
report("reviewer", cam, aim, 35, BAGS, (-0.62, -0.30, -60.0), 1.8)
for m in [(-0.66, -0.33, -60.0), (-0.72, -0.30, -62.0), (-0.78, -0.30, -65.0), (-0.75, -0.25, -68.0), (-0.70, -0.40, -55.0), (-0.80, -0.20, -70.0), (-0.85, -0.25, -66.0)]:
    report("cand", cam, aim, 35, BAGS, m, 1.8)
# shifted set: bags, receipt and camera move +x
for dx in (0.10, 0.15):
    c2 = (cam[0]+dx, cam[1], cam[2]); a2 = (aim[0]+dx, aim[1], aim[2])
    for m in [(-0.66, -0.33, -60.0), (-0.66, -0.30, -65.0), (-0.62, -0.36, -58.0)]:
        report(f"shift{dx}", c2, a2, 35, BAGS, m, 1.8, shift=(dx, 0))
