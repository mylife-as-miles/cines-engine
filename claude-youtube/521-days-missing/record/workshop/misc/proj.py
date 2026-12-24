import numpy as np, math
def cam(loc, aim, lens, shift_y=0.0, W=1280, H=720):
    loc, aim = np.array(loc, float), np.array(aim, float)
    f = aim - loc; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    fpx = lens / 36.0 * W
    def P(p):
        d = np.array(p, float) - loc
        z = d @ f
        x = W / 2 + fpx * (d @ r) / z
        y = H / 2 - fpx * (d @ u) / z + shift_y * W
        return round(float(x)), round(float(y)), round(float(z), 1)
    return P
cams = {
 "approach": ((9.0, 3.6, 1.3), (0.6, 12.4, 0.95), 30, 0.06),
 "window": ((3.6, 9.55, 0.2), (2.95, 12.0, 0.2), 50, 0.143),
 "wide": ((-20.5, -12.2, 1.1), (1.9, 7.75, 1.1), 24, 0.12),
 "door": ((-2.0, 6.0, 1.25), (-2.0, 12.0, 1.25), 40, 0.093),
 "high": ((-27.0, -24.0, 22.0), (3.0, 13.5, 0.5), 40, 0.0),
}
pts = {
 "house FL base": (-6, 12, 0), "house FR base": (6, 12, 0), "house BR base": (6, 20, 0), "ridge L": (-6.35, 16, 4.5), "ridge R": (6.35, 16, 4.5),
 "bwin c": (3.0, 12.1, 0.3), "bwin tl": (2.6, 11.96, 0.48), "bwin br": (3.4, 11.96, 0.12), "skirt top": (3.0, 11.93, 0.91),
 "phone": (2.84, 13.17, 0.18), "door c": (-2.0, 12, 1.75), "car front": (9.2, 18.1, 1.0), "car rear": (9.2, 13.1, 1.0),
 "trash": (11.35, 18.35, 0.4), "propane": (-8.2, 18.6, 0.6), "mailbox": (12.2, 5.5, 1.1), "lamp pole": (21, 5.4, 5),
 "lamp head": (21, 2.78, 7.0), "nb_hip": (235, 38, 2), "nb_shed": (197.8, 148, 2), "nb_mobile": (14.6, 200.4, 1.5),
 "fence S -20": (-20, -10.6, 0.6), "stoop": (-2.0, 10.75, 0.7),
}
for n, (l, a, lens, sh) in cams.items():
    P = cam(l, a, lens, sh)
    print("==", n)
    for k, p in pts.items():
        x, y, z = P(p)
        if z > 0 and -50 < x < 1330 and -50 < y < 770:
            print(f"   {k:16s} {x:5d} {y:5d}  d={z}")
