exec(open("$WORK/stub.py").read())
import house_exterior_far as far
W = 960; fpx = 135 / 36 * W; hor = 0.85 * 540
cols = np.linspace(0, W - 1, 13)
ca = math.atan2(far._V.y, far._V.x)
for k in range(3):
    far._layer(k)
out = []
for c in cols:
    ang = (c - W / 3) / fpx          # angle right of the house line
    az = ca - ang
    d = np.linspace(500, 20000, 8000)
    x = far.CAM_XY[0] + d * math.cos(az); y = far.CAM_XY[1] + d * math.sin(az)
    r = np.hypot(x, y)
    j = (np.round((np.arctan2(y, x) % (2 * math.pi)) / (2 * math.pi) * far.NA).astype(int)) % far.NA
    row = []
    for k, L in enumerate(far.LAYERS):
        inside = (r > L[0]) & (r < L[2])
        h = np.where(inside, far._shape(k, r, j) + far.BASE, -50)
        el = ((h - far.CAM_Z) / d).max()
        row.append(round(hor - el * fpx))
    out.append((int(c), row))
for o in out: print(o)
