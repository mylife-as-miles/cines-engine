import math
def gain(half):
    return 1 / (1 - half / math.tan(half))
def floor_E(P, zc, h, tilt_deg, spread_deg, L, x=0.0, n=40):
    half = math.radians(spread_deg / 2); g = gain(half); th = math.tan(half)
    t = math.radians(tilt_deg)
    ax = (0.0, -math.cos(t), -math.sin(t))   # beam axis: along -Y (toward camera), tipped down
    E = 0
    for k in range(n):
        z = zc - h / 2 + h * (k + 0.5) / n
        d = (x, -L, -z)
        dl = math.sqrt(sum(c * c for c in d)); u = [c / dl for c in d]
        cosa = sum(a * b for a, b in zip(u, ax))
        if cosa <= 0: continue
        tana = math.sqrt(max(0, 1 - cosa * cosa)) / cosa
        att = max(0.0, (1 - tana / th)) * g
        # lambert emission cos relative to the strip normal (= axis)
        I = (P / n) / math.pi * att * cosa
        E += I * (z / dl) / (dl * dl)
    return E
for cfg in [(170, 0.98, 1.9, 12, 40), (60, 0.45, 0.8, 15, 40), (60, 0.6, 1.1, 12, 50), (40, 0.5, 1.0, 10, 60), (80, 0.95, 1.8, 22, 50)]:
    P, zc, h, tilt, sp = cfg
    row = [floor_E(P, zc, h, tilt, sp, L) for L in (0.5, 1, 1.5, 2, 3, 4, 5, 7, 10, 14)]
    print(cfg, " ".join(f"{e:6.1f}" for e in row), " side(1.25,L=3)", round(floor_E(P, zc, h, tilt, sp, 3, x=1.0), 1))
print("pool floor under a 300 W fitting at 115 deg:", round(300 / math.pi * gain(math.radians(57.5)) / 2.59**2, 1))
