"""What stands in the bay and the corridor: the trolley, two stacking chairs, the sharps bin, a drip stand, small ward things.
All made here; no brand, no letters, nothing that could be read."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import hospital_bay_cloth as cloth
from hospital_bay_kit import (M, Noise, bevel, dup, fillet, frames, grid, holder, lathe, light, loft, mesh, only, prism, quads, rbox, round_rect, smooth,
                              span, spot, sweep, tube)

RX = (math.pi / 2, 0, 0)


# ---------------------------------------------------------------- wheels
def castor(p, x, y, turn, r=0.100, brake=True):
    """A 200 mm hospital castor: grey tyre, plastic guard, a fork, its pedal."""
    h = holder("castor", (x, y, 0), turn, p)
    w = holder("wheel", (0.038, 0, r), 0, h)
    w.rotation_euler = (0, math.pi / 2, 0)
    lathe("tyre", [(r - 0.020, -0.0150), (r - 0.006, -0.0165), (r - 0.001, -0.011), (r, 0.0), (r - 0.001, 0.011), (r - 0.006, 0.0165), (r - 0.020, 0.0150)], M["tyre rubber"], 64, parent=w, smooth=60)
    lathe("disc", [(0, -0.021), (0.018, -0.021), (0.020, -0.016), (0.030, -0.012), (r - 0.028, -0.014), (r - 0.0195, -0.0155), (r - 0.0195, 0.0155), (r - 0.028, 0.014), (0.030, 0.012), (0.020, 0.016), (0.018, 0.021), (0, 0.021)],
          M["grey plastic"], 48, parent=w)
    lathe("axle", [(0, -0.027), (0.008, -0.027), (0.009, -0.024), (0.009, 0.024), (0.008, 0.027), (0, 0.027)], M["chrome"], 20, parent=w)
    # a hood over the tyre and the swivel above
    hood = []
    for q in np.linspace(math.radians(18), math.radians(172), 18):
        rr = r + 0.007
        hood.append([(0.038 + a, rr * math.cos(q) * k, r + rr * math.sin(q) * k) for a, k in ((-0.024, 0.80), (-0.024, 0.985), (-0.017, 1.0), (0.017, 1.0), (0.024, 0.985), (0.024, 0.80), (0.021, 0.80), (0.021, 0.97), (-0.021, 0.97), (-0.021, 0.80))])
    loft("hood", hood[::-1], M["grey plastic"], parent=h, smooth=40)
    lathe("swivel", [(0, 0.196), (0.030, 0.196), (0.033, 0.204), (0.033, 0.222), (0.024, 0.230), (0.016, 0.232), (0.016, 0.300), (0, 0.300)], M["stainless"], 32, parent=h)
    if brake:
        pd = prism("pedal", round_rect(0.060, 0.100, 0.014, 5), 0.010, M["dark plastic"], 0.003, 2, parent=h, loc=(0.030, -0.125, 0.150))
        pd.rotation_euler.x = math.radians(-14)
    return h


# ---------------------------------------------------------------- the trolley
def side_rail(p, side, up=True, length=1.28, y0=-0.52):
    """A folding rail: three long bars on five turning posts; down, it hangs along the side."""
    h = holder("side rail", (side * 0.372, y0, 0.765), 0, p)
    lean = math.radians(6 if up else 168)
    H_ = 0.335
    n = 5

    def at(t, y, out=0.0):
        """t = height along a post."""
        dy = 0.10 if up else -0.06
        return (side * (0.006 + out), y + dy * t / H_ + 0.0, math.cos(lean) * t if up else -0.055 - 0.60 * t)
    for t, r in ((H_, 0.0125), (H_ * 0.66, 0.008), (H_ * 0.34, 0.008)):
        ends = [at(t, 0.0), at(t, length)]
        tube("rail bar", ends, r, M["chrome"], parent=h, seg=14)
        for e in ends:
            lathe("bar end", [(0, -0.006), (r * 0.8, -0.005), (r * 1.16, 0.0), (r * 1.16, 0.012), (0, 0.012)], M["grey plastic"], 18, parent=h, loc=(e[0], e[1] + (0.004 if e[1] > 0.5 else -0.004), e[2]), rot=(math.pi / 2, 0, 0))
    for k in range(n):
        y = 0.07 + (length - 0.14) * k / (n - 1)
        a, b = at(-0.01, y, 0.0), at(H_, y, 0.0)
        tube("rail post", [a, b], 0.0095, M["chrome"], parent=h, seg=12)
        for t in (0.0, H_ * 0.34, H_ * 0.66, H_):
            q = at(t, y)
            lathe("pivot", [(0, -0.015), (0.011, -0.015), (0.0125, -0.012), (0.0125, 0.012), (0.011, 0.015), (0, 0.015)], M["grey plastic"], 18, parent=h, loc=q, rot=(0, math.pi / 2, 0))
    rbox("rail carrier", (0.016, length + 0.05, 0.038), (-side * 0.012, length / 2, -0.012), M["grey enamel"], 0.004, 2, parent=h)
    rbox("rail catch", (0.026, 0.055, 0.030), (side * 0.004, length + 0.03, 0.0), M["call red"], 0.005, 2, parent=h)
    return h


def trolley(name, loc, rz=0.0, made=True, rails=(True, False), iv=True):
    """An emergency department trolley, feet towards -y. made: sheet, pillow, blanket. rails: (its left, its right) up? "either": both
    ways are built, and a camera shows "rail_up" or "rail_down"."""
    p = holder(name, loc, rz)
    # chassis: a long moulded cover over the base tubes, two bellows columns, four wheels
    for sx in (-1, 1):
        tube("base tube", [(sx * 0.265, -0.80, 0.245), (sx * 0.265, 0.80, 0.245)], 0.020, M["grey enamel"], parent=p, seg=16)
        for sy in (-1, 1):
            castor(p, sx * 0.265 - 0.0, sy * 0.80, {(-1, -1): 24, (1, -1): -31, (-1, 1): 12, (1, 1): 158}[(sx, sy)])
    rings = []
    for z, w, l, r in ((0.215, 0.50, 1.46, 0.08), (0.225, 0.535, 1.50, 0.09), (0.300, 0.540, 1.50, 0.09), (0.322, 0.52, 1.46, 0.085), (0.330, 0.47, 1.40, 0.07), (0.318, 0.42, 1.34, 0.06)):
        rings.append([(x, y, z) for x, y in round_rect(w, l, r, 8)])
    loft("base cover", rings, M["trolley grey"], parent=p, smooth=40)
    for sy in (-0.42, 0.42):
        prof = [(0.0, 0.318), (0.088, 0.318), (0.090, 0.330)]
        k = 11
        for j in range(k):
            z = 0.335 + 0.0285 * j
            prof += [(0.078, z), (0.090, z + 0.014)]
        prof += [(0.078, 0.335 + 0.0285 * k), (0.095, 0.655), (0.0, 0.655)]
        lathe("bellows", prof, M["tyre rubber"], 40, parent=p, loc=(0, sy, 0), smooth=20)
    for sx in (-1, 1):                                                              # the long red and green steering pedals' plain cousins
        tube("pedal bar", [(sx * 0.10, -0.765, 0.27), (sx * 0.10, -0.885, 0.235), (sx * 0.17, -0.905, 0.232)], 0.009, M["stainless"], bend=0.03, parent=p, seg=10)
        rbox("pedal foot", (0.090, 0.034, 0.014), (sx * 0.19, -0.908, 0.232), M["dark plastic"], 0.005, 2, parent=p)
    # the platform
    for sx in (-1, 1):
        tube("frame tube", [(sx * 0.300, -0.985, 0.672), (sx * 0.300, 0.985, 0.672)], 0.019, M["grey enamel"], parent=p, seg=16)
    for y in (-0.90, -0.42, 0.42, 0.90):
        rbox("cross", (0.60, 0.050, 0.030), (0, y, 0.668), M["grey enamel"], 0.004, 2, parent=p)
    b = cloth.BED
    rbox("seat deck", (0.620, b["hinge"] - b["foot"] + 0.02, 0.012), (0, (b["hinge"] + b["foot"]) / 2, b["top"] - b["thick"] - 0.010), M["trolley grey"], 0.003, 2, parent=p)
    a = math.radians(b["tilt"])
    back = holder("backrest", (0, b["hinge"] + 0.012, b["top"] - b["thick"] - 0.006), 0, p)
    back.rotation_euler.x = a
    rbox("back deck", (0.620, 0.775, 0.012), (0, 0.395, -0.004), M["trolley grey"], 0.003, 2, parent=back)
    for sx in (-1, 1):
        tube("back tube", [(sx * 0.27, 0.0, -0.022), (sx * 0.27, 0.77, -0.022)], 0.013, M["grey enamel"], parent=back, seg=12)
        tube("gas strut", [(sx * 0.20, 0.30, 0.668), (sx * 0.20, b["hinge"] + 0.47, b["top"] - b["thick"] + 0.30)], [0.011, 0.007], M["chrome"], parent=p, seg=12)
    V, F = cloth.mattress()
    mesh("mattress", V, F, M["mattress vinyl"], smooth=70, parent=p)
    s, y, z, ang = cloth.bed_line(110)
    t = b["thick"]
    hw = b["half"]
    for off in (-0.018, -t + 0.018):                                                # piped seams round its edge
        pts = [(hw + 0.0006, yy - off * math.sin(q), zz + off * math.cos(q)) for yy, zz, q in zip(y[6:-6:4], z[6:-6:4], ang[6:-6:4])]
        for sx in (-1, 1):
            tube("piping", [(sx * (x - 0.0035), yy, zz) for x, yy, zz in pts], 0.0032, M["mattress vinyl"], parent=p, seg=8)
    # ends: a push bar at the head, a bumper bar at the foot, roller buffers on the corners
    tube("push bar", [(-0.30, 0.985, 0.672), (-0.30, 1.045, 0.690), (-0.30, 1.065, 0.965), (0.30, 1.065, 0.965), (0.30, 1.045, 0.690), (0.30, 0.985, 0.672)], 0.0145, M["stainless"], bend=0.05, parent=p, seg=14)
    for sx in (-1, 1):
        tube("grip", [(sx * 0.10, 1.065, 0.965), (sx * 0.235, 1.065, 0.965)], 0.019, M["dark plastic"], parent=p, seg=18)
    tube("end bar", [(-0.30, -0.985, 0.672), (-0.30, -1.035, 0.676), (0.30, -1.035, 0.676), (0.30, -0.985, 0.672)], 0.0145, M["stainless"], bend=0.045, parent=p, seg=14)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lathe("buffer", [(0, -0.020), (0.040, -0.019), (0.046, -0.012), (0.046, 0.012), (0.040, 0.019), (0, 0.020)], M["dark plastic"], 32, parent=p, loc=(sx * 0.345, sy * 1.005, 0.672))
            rbox("buffer arm", (0.050, 0.030, 0.012), (sx * 0.318, sy * 1.000, 0.672), M["grey enamel"], 0.002, 2, parent=p)
    for side, up in zip((-1, 1), rails):
        if up == "either":
            only("rail_up", side_rail(p, side, True))
            only("rail_down", side_rail(p, side, False))
        else:
            side_rail(p, side, up)
    # underneath: an oxygen cylinder lying in its cradle, a clip for papers
    c = holder("cylinder", (-0.02, -0.15, 0.400), 0, p)
    c.rotation_euler = (math.pi / 2, 0, math.radians(1.2))
    lathe("bottle", [(0, -0.26), (0.030, -0.259), (0.046, -0.250), (0.0505, -0.235), (0.0505, 0.16), (0.047, 0.195), (0.036, 0.220), (0.020, 0.233), (0.014, 0.236), (0.014, 0.262), (0, 0.262)], M["white enamel"], 48, parent=c)
    lathe("valve", [(0, 0.262), (0.022, 0.262), (0.024, 0.268), (0.024, 0.312), (0.016, 0.322), (0, 0.322)], M["grey plastic"], 32, parent=c)
    for yy in (-0.32, 0.0):
        tube("cradle", [(-0.085, yy, 0.412), (-0.060, yy, 0.352), (0.020, yy, 0.346), (0.050, yy, 0.412)], 0.005, M["stainless"], bend=0.03, parent=p, seg=8)
    if iv:
        tube("iv pole", [(-0.318, 0.955, 0.56), (-0.318, 0.955, 1.56)], 0.0125, M["chrome"], parent=p, seg=18)
        tube("iv pole", [(-0.318, 0.955, 1.50), (-0.318, 0.955, 1.990)], 0.0085, M["chrome"], parent=p, seg=14)
        lathe("iv collar", [(0, 0), (0.020, 0), (0.021, 0.004), (0.021, 0.030), (0.014, 0.036), (0, 0.036)], M["dark plastic"], 24, parent=p, loc=(-0.318, 0.955, 1.530))
        for q in (20, 200):
            c_, s_ = math.cos(math.radians(q)), math.sin(math.radians(q))
            tube("iv hook", [(-0.318, 0.955, 1.985), (-0.318 + 0.085 * c_, 0.955 + 0.085 * s_, 1.985), (-0.318 + 0.105 * c_, 0.955 + 0.105 * s_, 1.965), (-0.318 + 0.118 * c_, 0.955 + 0.118 * s_, 1.998)], 0.0038, M["chrome"], bend=0.016, parent=p, seg=8)
        rbox("iv clamp", (0.040, 0.050, 0.060), (-0.312, 0.962, 0.672), M["dark plastic"], 0.006, 2, parent=p)
    if made:
        bedding(p)
    return p


def bedding(p):
    c = cloth.sheet()
    grid("sheet", c["P"].astype(float), M["sheet"], uv=c["uv"], parent=p, thick=0.0006, sub=1)
    b = cloth.BED
    q = cloth.pillow()
    a = math.radians(b["tilt"])
    h = holder("pillow place", (0, 0, 0), 0, p)
    d = 0.330                                                                       # up the slope from the hinge
    off = 0.085 - 0.022                                                             # the pillow's own underside is at -0.085: it lies heavily, a little into the sheet and the mattress
    h.location = (0.022, b["hinge"] + d * math.cos(a) - off * math.sin(a), b["top"] + d * math.sin(a) + off * math.cos(a))
    h.rotation_euler = (a, 0, 0)
    h2 = holder("pillow turn", (0, 0, 0), -4.0, h)
    o = mesh("pillow", q["V"], q["F"].astype(int), M["pillowcase"], smooth=179, uv=q["uv"], parent=h2)
    o.modifiers.new("sub", "SUBSURF").render_levels = 1
    k = cloth.blanket()
    P = k["P"].astype(float)
    top = c["P"].reshape(-1, 3)
    near = top[(np.abs(top[:, 0]) < 0.24) & (top[:, 1] > -0.93) & (top[:, 1] < -0.55)]
    z = float(np.percentile(near[:, 2], 80)) if len(near) else b["top"]
    bl = holder("blanket place", (0.015, -0.735, z - 0.004), 4.5, p)
    grid("blanket", P, M["blanket"], uv=k["uv"], parent=bl, thick=0.0095, offset=0.0, sub=0)


# ---------------------------------------------------------------- chairs
def chair(name, loc, rz, tint="chair blue"):
    """A moulded stacking chair: one shell, seat and back in a single curve, on bent steel legs. Faces -y."""
    p = holder(name, loc, rz)
    key = [(-0.235, 0.398), (-0.228, 0.425), (-0.205, 0.442), (-0.150, 0.447), (-0.050, 0.438), (0.050, 0.428), (0.120, 0.430), (0.168, 0.452), (0.196, 0.500), (0.212, 0.560), (0.232, 0.650), (0.258, 0.745), (0.276, 0.795), (0.292, 0.812), (0.304, 0.806)]
    P = np.array(key)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    n = 78
    e = np.linspace(0, 1, n)
    t = d[-1] * (e + 0.055 * np.sin(2 * np.pi * e) * -1.0)                          # rows closer together at the front edge and the top
    yc, zc = np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])
    for _ in range(3):
        yc[1:-1], zc[1:-1] = (yc[:-2] + 2 * yc[1:-1] + yc[2:]) / 4, (zc[:-2] + 2 * zc[1:-1] + zc[2:]) / 4
    T = np.stack([np.gradient(yc), np.gradient(zc)], 1)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    nrm = np.stack([-T[:, 1], T[:, 0]], 1)                                          # away from the sitter's side: up from the seat
    f = t / t[-1]
    half = np.interp(f, [0, 0.20, 0.45, 0.55, 0.75, 1.0], [0.212, 0.220, 0.214, 0.212, 0.220, 0.212])
    for edge_, r in ((t, 0.060), (t[-1] - t, 0.075)):                               # the corners are rounded off generously
        q = np.clip(r - edge_, 0, r)
        half = half - (r - np.sqrt(np.maximum(r * r - q * q, 0)))
    curl = np.interp(f, [0, 0.10, 0.30, 0.48, 0.62, 0.85, 1.0], [0.000, 0.010, 0.026, 0.044, 0.050, 0.036, 0.018])
    nu = 45
    u = np.linspace(-1, 1, nu)
    G = np.zeros((n, nu, 3))
    for i in range(n):
        lift = curl[i] * np.abs(u) ** 3.2 - 0.008 * np.exp(-((np.abs(u) - 0.45) / 0.26) ** 2) * (f[i] < 0.5)
        G[i, :, 0] = half[i] * u
        G[i, :, 1] = yc[i] + nrm[i, 0] * lift
        G[i, :, 2] = zc[i] + nrm[i, 1] * lift
    Q = quads(n, nu)
    mid = G.reshape(-1, 3)[Q].mean(1)
    row = Q[:, 0] // nu
    top_d = (t[-1] - t)[row]
    Q = Q[~((np.abs(mid[:, 0]) < 0.056) & (top_d > 0.050) & (top_d < 0.084))]       # the slot a hand lifts it by
    uu, vv = np.meshgrid(u, f)
    sh = mesh("shell", G.reshape(-1, 3), Q, M[tint], smooth=179, uv=np.stack([uu, vv], -1).reshape(-1, 2), parent=p)
    md = sh.modifiers.new("sub", "SUBSURF")
    md.levels = md.render_levels = 1
    md = sh.modifiers.new("thick", "SOLIDIFY")
    md.thickness, md.offset, md.use_rim = 0.0046, -1.0, True
    for sx in (-1, 1):
        x = sx * 0.185
        tube("leg", [(sx * 0.232, -0.205, 0.0), (x, -0.160, 0.418), (x * 0.94, 0.125, 0.408), (sx * 0.228, 0.235, 0.0)], 0.0110, M["chair steel"], bend=0.055, parent=p, seg=16, n=9)
        for y, xx in ((-0.205, 0.232), (0.235, 0.228)):
            lathe("foot", [(0, 0), (0.0145, 0), (0.0160, 0.004), (0.0150, 0.024), (0.0115, 0.028), (0, 0.028)], M["dark plastic"], 24, parent=p, loc=(sx * xx, y, 0))
    for y, z in ((-0.100, 0.4145), (0.085, 0.4085)):
        tube("brace", [(-0.182, y, z), (0.182, y, z)], 0.0085, M["chair steel"], parent=p, seg=12)
    return p


# ---------------------------------------------------------------- small things on the walls and the floor
def sharps(loc, rz=0.0):
    """The yellow bin for needles on its wall bracket, a little under half full; its label left blank. Back to +y."""
    p = holder("sharps bin", loc, rz)
    rings = []
    for z, w, d, r in ((0.0, 0.176, 0.118, 0.020), (0.004, 0.184, 0.126, 0.022), (0.060, 0.190, 0.131, 0.022), (0.235, 0.206, 0.143, 0.023), (0.240, 0.214, 0.151, 0.025), (0.252, 0.214, 0.151, 0.025)):
        rings.append([(x, y, z) for x, y in round_rect(w, d, r, 7)])
    loft("sharps body", rings, M["sharps yellow"], parent=p, smooth=40)
    rings = []
    for z, w, d, r in ((0.246, 0.222, 0.158, 0.027), (0.262, 0.222, 0.158, 0.027), (0.270, 0.216, 0.152, 0.026), (0.292, 0.196, 0.130, 0.030), (0.297, 0.186, 0.120, 0.028)):
        rings.append([(x, y, z) for x, y in round_rect(w, d, r, 7)])
    loft("sharps lid", rings, M["sharps lid"], parent=p, smooth=40)
    fl = prism("sharps flap", round_rect(0.128, 0.074, 0.020, 6), 0.012, M["sharps lid"], 0.004, 3, parent=p, loc=(-0.006, -0.006, 0.2955))
    fl.rotation_euler.x = math.radians(4)
    rbox("flap lip", (0.060, 0.020, 0.006), (-0.006, -0.046, 0.306), M["sharps lid"], 0.002, 2, parent=p)
    tube("carry handle", [(-0.085, 0.0, 0.290), (-0.085, 0.006, 0.338), (0.085, 0.006, 0.338), (0.085, 0.0, 0.290)], 0.0055, M["sharps lid"], bend=0.035, parent=p, seg=10)
    lab = rbox("sharps label", (0.122, 0.0008, 0.098), (0.004, -0.0697, 0.135), M["label"], 0.0002, 1, parent=p)
    lab.rotation_euler.x = math.radians(-2.0)
    rbox("label band", (0.122, 0.0009, 0.016), (0.004, -0.0712, 0.176), M["call red"], 0.0002, 1, parent=p).rotation_euler.x = math.radians(-2.0)
    for k in range(5):
        rbox("label rule", (0.100, 0.0008, 0.0012), (0.004, -0.0700 + 0.00003 * k, 0.158 - 0.014 * k), M["clock black"], 0, parent=p).rotation_euler.x = math.radians(-2.0)
    # bracket
    tube("bracket", [(-0.115, 0.082, 0.140), (-0.115, -0.060, 0.140), (-0.095, -0.0785, 0.140), (0.095, -0.0785, 0.140), (0.115, -0.060, 0.140), (0.115, 0.082, 0.140)], 0.0032, M["white enamel"], bend=0.015, parent=p, seg=8)
    span("bracket plate", (-0.12, 0.12), (0.080, 0.084), (0.06, 0.24), M["white enamel"], 0.001, 1, p)
    span("bracket shelf", (-0.085, 0.085), (-0.055, 0.084), (-0.006, -0.002), M["white enamel"], 0.001, 1, p)
    return p


def dispenser(loc, rz=0.0, kind="gel"):
    """On the wall: a hand-gel bottle in its white holder, or three open boxes of gloves. Back to +y at y 0."""
    p = holder("dispenser", loc, rz)
    if kind == "gel":
        rings = [[(x, y - 0.052, z) for x, y in round_rect(w, d, 0.016, 6)] for z, w, d in ((0.0, 0.094, 0.082), (0.006, 0.104, 0.092), (0.185, 0.112, 0.100), (0.205, 0.108, 0.096), (0.212, 0.094, 0.082))]
        loft("gel case", rings, M["white plastic"], parent=p, smooth=40)
        rbox("gel lever", (0.066, 0.020, 0.100), (0, -0.108, 0.022), M["grey plastic"], 0.006, 3, parent=p).rotation_euler.x = math.radians(8)
        rbox("gel window", (0.020, 0.004, 0.100), (0, -0.101, 0.130), M["tubing"], 0.002, 2, parent=p)
        rbox("drip tray", (0.090, 0.080, 0.010), (0, -0.048, -0.110), M["white plastic"], 0.003, 2, parent=p)
        span("tray back", (-0.030, 0.030), (-0.012, 0), (-0.115, 0.0), M["white plastic"], 0.002, 2, p)
    else:
        for k, c in enumerate(("glove box", "label", "glove box")):
            z = 0.005 + 0.135 * k
            b = rbox("glove carton", (0.242, 0.086, 0.124), (0, -0.050, z + 0.062), M[c], 0.003, 2, parent=p)
            del b
            o = prism("opening", round_rect(0.120, 0.034, 0.016, 7), 0.0012, M["black plastic"], 0, parent=p, loc=(0.006, -0.0932, z + 0.064), rot=RX)
            del o
            N = Noise(20 + k)                                                       # a glove half pulled out
            n = 16
            G = np.zeros((n, n, 3))
            for i in range(n):
                for j in range(n):
                    a, e = (j / (n - 1) - 0.5), i / (n - 1)
                    G[i, j] = (0.006 + a * (0.075 - 0.020 * e) + 0.012 * N(a * 5 + 3, e * 3), -0.090 - 0.030 * math.sin(e * 2.2) - 0.010 * N(a * 7, e * 4 + 2) * e, z + 0.068 - 0.052 * e + 0.018 * math.sin(e * 3.0) + 0.006 * N(a * 9, e * 6))
            grid("glove", G, M["glove"], thick=0.0008, parent=p, sub=1)
        for s in (-1, 1):
            span("carton rack", (s * 0.126 - 0.0015, s * 0.126 + 0.0015), (-0.095, 0), (0.0, 0.41), M["clear plastic"], 0.0005, 1, p)
        for k in range(4):
            span("carton shelf", (-0.126, 0.126), (-0.095, 0), (0.0 + 0.135 * k - 0.0015, 0.0 + 0.135 * k + 0.0015), M["clear plastic"], 0.0005, 1, p)
    return p


def pedal_bin(loc, rz=0.0):
    p = holder("pedal bin", loc, rz)
    for z0, z1, w in ((0.03, 0.62, 0.0),):
        rings = [[(x, y, z) for x, y in round_rect(0.30 + w_, 0.30 + w_, 0.030, 6)] for z, w_ in ((z0, -0.006), (z0 + 0.01, 0.0), (z1 - 0.01, 0.0), (z1, -0.006))]
        loft("bin body", rings, M["white enamel"], parent=p, smooth=40)
    rings = [[(x, y, z) for x, y in round_rect(w, w, 0.034, 6)] for z, w in ((0.622, 0.308), (0.632, 0.314), (0.648, 0.314), (0.660, 0.296), (0.664, 0.26))]
    loft("bin lid", rings, M["grey plastic"], parent=p, smooth=40)
    rbox("bin pedal", (0.09, 0.05, 0.012), (0, -0.175, 0.045), M["stainless"], 0.004, 2, parent=p)
    rbox("bin foot", (0.28, 0.28, 0.03), (0, 0, 0.015), M["dark plastic"], 0.006, 2, parent=p)
    # the bag's edge, folded over the rim
    G = np.zeros((7, 97, 3))
    N = Noise(31)
    ol = np.array(round_rect(0.306, 0.306, 0.034, 23))
    ol = np.concatenate([ol, ol[:1]])
    for i in range(7):
        e = i / 6
        for j in range(97):
            x, y = ol[j % len(ol)]
            k = 1 + 0.018 * N(j * 0.9, e * 2) * (0.3 + e)
            G[i, j] = (x * k, y * k, 0.624 - e * (0.070 + 0.022 * N(j * 0.35 + 7, 3)))
    grid("bin bag", G, M["bin bag"], parent=p)
    return p


def drip_stand(loc, rz=0.0, top=1.95, bag=False):
    p = holder("drip stand", loc, rz)
    for k in range(5):
        a = math.radians(72 * k + 10)
        c, s = math.cos(a), math.sin(a)
        tube("stand leg", [(0.022 * c, 0.022 * s, 0.108), (0.15 * c, 0.15 * s, 0.100), (0.285 * c, 0.285 * s, 0.082)], [0.014, 0.012, 0.010], M["grey plastic"], parent=p, seg=12)
        w = holder("stand wheel", (0.285 * c, 0.285 * s, 0.026), 72 * k + 47, p)
        for d in (-0.011, 0.011):
            lathe("stand tyre", [(0, -0.007), (0.022, -0.007), (0.026, -0.004), (0.026, 0.004), (0.022, 0.007), (0, 0.007)], M["dark plastic"], 28, parent=w, loc=(d, 0, 0), rot=(0, math.pi / 2, 0))
        tube("stand stem", [(0, 0, 0.0), (0, 0, 0.055)], 0.006, M["chrome"], parent=w, seg=8)
    lathe("stand hub", [(0, 0.085), (0.034, 0.086), (0.038, 0.094), (0.036, 0.122), (0.020, 0.134), (0, 0.134)], M["grey plastic"], 32, parent=p)
    tube("stand pole", [(0, 0, 0.12), (0, 0, 1.18)], 0.0125, M["chrome"], parent=p, seg=18)
    tube("stand pole", [(0, 0, 1.15), (0, 0, top)], 0.0085, M["chrome"], parent=p, seg=14)
    lathe("stand collar", [(0, 1.155), (0.019, 1.155), (0.021, 1.160), (0.021, 1.190), (0.013, 1.196), (0, 1.196)], M["dark plastic"], 24, parent=p)
    rbox("stand knob", (0.030, 0.012, 0.016), (0.028, 0, 1.175), M["dark plastic"], 0.004, 2, parent=p)
    for q in (0, 90, 180, 270):
        c, s = math.cos(math.radians(q)), math.sin(math.radians(q))
        tube("stand hook", [(0, 0, top - 0.004), (0.070 * c, 0.070 * s, top - 0.004), (0.092 * c, 0.092 * s, top - 0.022), (0.104 * c, 0.104 * s, top + 0.010)], 0.0035, M["chrome"], bend=0.014, parent=p, seg=8)
    return p


EXAM = dict(loc=(-2.30, 4.78), head=(-2.24, 4.74, 1.16), aim=(-2.02, 3.22, 1.10), power=30.0)   # the lamp pushed aside behind the curtain
SHADE = dict(loc=(-2.27, 3.74, 0.46), faces=(1.0, 0.0), room=(0.80, 0.55, 1.60))                 # hips of a seated shape: its shadow falls on the cloth


def exam_lamp(at=EXAM):
    """An examination lamp on castors, pushed out of the way and left on: it lights the inner side of the curtain, and would throw
    the shadow of anybody between on the cloth. The curtain hides it from `wide` and `bay`."""
    from hospital_bay_layers import group
    from hospital_bay_kit import light
    from mathutils import Vector
    x, y = at["loc"]
    p = drip_stand((x, y, 0), 40, top=0.98)
    for o in [o for o in p.children if o.name.startswith("stand hook")]:
        bpy.data.objects.remove(o)
    h, a = Vector(at["head"]), Vector(at["aim"])
    d = (a - h).normalized()
    tube("lamp neck", [(x, y, 0.96), (x - 0.01, y + 0.03, 1.10), (x + 0.005, y + 0.10, 1.24), tuple(h - d * 0.14 + Vector((0, 0, 0.05))), tuple(h - d * 0.045)], 0.0085, M["dark plastic"], bend=0.06, seg=12)
    c = holder("exam head", tuple(h))
    c.rotation_mode = "QUATERNION"
    c.rotation_quaternion = d.to_track_quat("Z", "Y")
    lathe("exam shell", [(0, -0.052), (0.020, -0.050), (0.040, -0.040), (0.062, -0.018), (0.068, 0.004), (0.066, 0.010), (0.060, 0.008), (0.058, -0.004), (0, -0.006)], M["white enamel"], 56, parent=c, smooth=40)
    lathe("exam lens", [(0, 0.000), (0.056, -0.001), (0.058, -0.004)], M["exam glow"], 48, parent=c, smooth=60)
    li = light("exam light", "AREA", tuple(h + d * 0.012), at["power"], (0.80, 1.00, 0.88), (0.105, 0.105), aim=tuple(a), spread=150)
    li.data.shape = "DISK"
    group("exam", li, *[o for o in c.children if o.name.startswith("exam lens")])


def sitter(at=SHADE):
    """A stand-in for whoever will sit behind the curtain: a clothed shape on a chair, bent forward, elbows on the knees, a hood down on
    its back. Only its shadow exists: no lens and no mirror sees it. Hidden unless a camera asks (shade="sit")."""
    from hospital_bay_kit import loft as lo
    p = holder("sitter", at["loc"], math.degrees(math.atan2(at["faces"][1], at["faces"][0])))
    made = []

    def body(name, path, rad, n=20, flat=1.0):
        rings = []
        for i, (q, r) in enumerate(zip(path, rad)):
            a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
            t = np.array(b, float) - np.array(a, float)
            t /= np.linalg.norm(t)
            s_ = np.array([0.0, 1.0, 0.0])
            s_ = s_ - t * s_.dot(t)
            s_ /= np.linalg.norm(s_)
            u_ = np.cross(s_, t)
            rings.append([tuple(np.array(q, float) + s_ * (r * flat * math.cos(w)) + u_ * (r * math.sin(w))) for w in np.linspace(0, 2 * math.pi, n, endpoint=False)])
        made.append(lo(name, rings, M["dark plastic"], parent=p, smooth=179))
    body("coat", [(-0.10, 0, -0.06), (-0.10, 0, 0.06), (-0.04, 0, 0.22), (0.05, 0, 0.37), (0.15, 0, 0.49), (0.21, 0, 0.545), (0.235, 0, 0.56)], [0.125, 0.165, 0.158, 0.160, 0.140, 0.095, 0.05], flat=1.28)
    body("hood", [(0.06, 0, 0.50), (0.12, 0, 0.58), (0.19, 0, 0.60)], [0.045, 0.072, 0.05], flat=1.5)
    body("head", [(0.205, 0, 0.545), (0.235, 0, 0.60), (0.262, 0, 0.655), (0.285, 0, 0.705), (0.292, 0, 0.745), (0.290, 0, 0.768)], [0.056, 0.064, 0.094, 0.103, 0.082, 0.030], flat=0.82)
    body("hair", [(0.235, 0, 0.645), (0.252, 0, 0.705), (0.275, 0, 0.762), (0.285, 0, 0.785)], [0.070, 0.104, 0.082, 0.025], flat=0.9)
    for sy in (-1, 1):
        y_ = sy * 0.105
        body("leg", [(-0.08, y_, 0.02), (0.18, y_ * 1.1, 0.06), (0.40, y_ * 1.3, 0.055), (0.455, y_ * 1.3, 0.00), (0.43, y_ * 1.3, -0.16), (0.40, y_ * 1.3, -0.40)], [0.105, 0.092, 0.078, 0.072, 0.066, 0.060])
        body("shoe", [(0.34, y_ * 1.3, -0.425), (0.42, y_ * 1.3, -0.415), (0.56, y_ * 1.35, -0.435)], [0.030, 0.048, 0.026])
        body("arm", [(0.13, sy * 0.20, 0.44), (0.19, sy * 0.23, 0.30), (0.30, sy * 0.19, 0.165), (0.40, sy * 0.10, 0.20), (0.475, sy * 0.03, 0.225)], [0.070, 0.064, 0.058, 0.046, 0.034])
    seat = at["loc"]
    made.append(rbox("shade seat", (0.42, 0.42, 0.03), (-0.02, 0, -0.085), M["dark plastic"], 0.01, 2, parent=p))
    made.append(rbox("shade back", (0.03, 0.40, 0.34), (-0.235, 0, 0.16), M["dark plastic"], 0.01, 2, rot=(0, math.radians(-8), 0), parent=p))
    del seat
    for o in made:
        o.visible_camera = o.visible_glossy = o.visible_diffuse = False
        o.hide_render = True
    return made


def shade(on):
    """Put the stand-in behind the curtain, or take it away."""
    for o in bpy.data.objects["sitter"].children:
        o.hide_render = not on


# ---------------------------------------------------------------- places for people
SEAT = dict(loc=(-1.455, 5.055, 0.803), faces=(-0.819, 0.574))                                  # on the trolley's far edge, his back to the gap
NURSE = dict(loc=(-1.25, 2.86, 0.0), faces=(0.12, 0.99))                                        # she has just drawn the curtain: its edge is in her right hand, (-0.90, 3.20, 1.40)
OFFICERS = (dict(loc=(1.02, 6.55, 0.0), faces=(-0.62, 0.78)), dict(loc=(1.66, 7.05, 0.0), faces=(-0.95, 0.30)))


def people():
    """Marked places (empties), the light of his phone, and a stand-in that shows his size (`figure`)."""
    from hospital_bay_layers import group
    f = np.array(SEAT["faces"])
    spot("student_spot", SEAT["loc"], SEAT["faces"])
    spot("nurse_spot", NURSE["loc"], NURSE["faces"])
    for n, o in zip("ab", OFFICERS):
        spot(f"officer_{n}_spot", o["loc"], o["faces"])
    x, y, z = SEAT["loc"]
    hand = (x + 0.40 * f[0], y + 0.40 * f[1], z + 0.37)
    spot("phone_spot", hand, tuple(-f))
    face = (x + 0.13 * f[0], y + 0.13 * f[1], z + 0.74)
    a = light("phone", "AREA", hand, 7.0, PHONE, (0.065, 0.135), aim=face, spread=170)
    group("phone", a)
    # what of it reaches the curtain: a pool on the inner side of the cloth, beside him. It lights nothing else
    b = light("phone on the cloth", "SPOT", (-1.24, 3.96, 1.24), 60.0, (0.32, 0.58, 1.00), radius=0.05, aim=(-1.10, 3.22, 1.28), cone=74, blend=1.0)
    c = bpy.data.collections.new("curtain only")
    c.objects.link(bpy.data.objects["curtain"])
    b.light_linking.receiver_collection = c
    group("glow", b)
    only("figure", figure())


PHONE = (0.58, 0.79, 1.00)


def alone(lamp, objs, blocks=None):
    """This lamp lights only these things, and only these (or blocks) throw a shadow in it."""
    for what, those in (("receiver_collection", objs), ("blocker_collection", objs if blocks is None else blocks)):
        c = bpy.data.collections.new(f"{lamp.name} {what[:5]}")
        for o in those:
            c.objects.link(o)
        setattr(lamp.light_linking, what, c)


def phone_light(him, eye=(0.55, 0.15, 1.22), away=-10.0, tip=25.0):
    """The cast's own student holds a phone. He turns `away` degrees about his seat, so that only ear, neck and hair are seen; the phone is
    tipped towards the picture's eye, and its light falls on his bandage, his sleeves and the front of his hood. Three lamps are his alone: the wall
    lamp's across his back (group "side"), a low cool one from our side of the bay, weak (group "fill"), and the corridor's along his shoulder and hood ("edge")."""
    from hospital_bay_layers import group
    seat = him.root.matrix_world.translation.copy()
    him.root.matrix_world = Matrix.Translation(seat) @ Matrix.Rotation(math.radians(away), 4, "Z") @ Matrix.Translation(-seat) @ him.root.matrix_world
    bpy.context.view_layer.update()
    m, way = him.phone.matrix_world.copy(), him.screen()[1]
    axis = way.cross((Vector(eye) - m.translation).normalized())
    him.phone.matrix_world = Matrix.Translation(m.translation) @ Matrix.Rotation(math.radians(tip), 4, axis) @ Matrix.Translation(-m.translation) @ m
    bpy.context.view_layer.update()
    at, way = him.screen()
    a = bpy.data.objects["phone"]
    a.location, a.rotation_euler = at + way * 0.006, way.to_track_quat("-Z", "Y").to_euler()
    him.glow(2.5, PHONE)
    group("screen", him.phone)                                                       # the glass itself; "phone" is the light it throws
    his = [o for o in him.objects if o.type in ("MESH", "CURVES") and not o.get("never_rendered")]
    skin = [o for o in his if o is not him.phone]
    dark = [o for o in his if not any(q in o.name.lower() for q in ("shoe", "sole", "lace", "trainer", "sneaker", "sock"))]     # white shoes in this lamp would be the brightest thing in the bay
    bed = [bpy.data.objects[n] for n in ("sheet", "blanket") if n in bpy.data.objects]
    b = light("screen on him", "AREA", at + way * 0.012, 3.0, PHONE, (0.060, 0.130), aim=at + way, spread=175)
    alone(b, skin)
    group("phone", b)
    back = him.joint("spine_03") if "spine_03" in him.rig.pose.bones else seat + Vector((0, 0, 1.2))
    f = light("our lamp", "AREA", back + Vector((-0.30, -2.35, -0.25)), 90.0, (0.80, 1.00, 0.97), (0.60, 0.45), aim=back + Vector((0, 0, 0.05)), spread=120)
    alone(f, dark, his)
    g = light("our lamp on the bed", "AREA", back + Vector((-0.30, -2.35, -0.25)), 12.0, (0.80, 1.00, 0.97), (0.60, 0.45), aim=back, spread=120)
    alone(g, bed, his + bed)
    group("fill", f)
    group("bed", g)
    s = light("wall lamp across him", "AREA", back + Vector((1.753, 0.338, 0.45)), 45.0, (0.84, 1.00, 0.82), (0.45, 0.40), aim=back + Vector((0, 0, 0.05)), spread=120)
    alone(s, dark, his)                                                              # from the side of the lamp one sees: across the folds, right shoulder to left hip
    group("side", s)
    e = light("corridor on him", "AREA", back + Vector((1.75, 2.10, 0.85)), 220.0, (0.72, 0.93, 1.00), (0.25, 0.90), aim=back + Vector((0, 0, 0.15)), spread=120)
    alone(e, skin)
    group("edge", e)


def figure(at=SEAT, phone=True):
    """A stand-in, seen from behind: a hooded top, jeans, short hair, the head bent over a phone. It shows how big he will be and how the
    light falls on a back; the film uses the cast's own student."""
    N = Noise(21)
    p = holder("figure", at["loc"], math.degrees(math.atan2(at["faces"][1], at["faces"][0])))

    def body(name, path, wide, deep, m, n=56, rings=46, power=2.5, wrinkle=0.0, fq=(5.0, 16.0)):
        """path: points (x forward, y left, z up); wide across, deep along; eased between, wrinkled along the folds."""
        path = np.array(path, float)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        t = np.linspace(0, s[-1], rings)

        def ease(v):
            v = np.asarray(v, float)
            r = np.interp(t, s, v)
            for _ in range(5):
                r[1:-1] = (r[:-2] + 2 * r[1:-1] + r[2:]) / 4
            return r
        c = np.stack([ease(path[:, k]) for k in range(3)], 1)
        w, d = ease(wide), ease(deep)
        out = []
        for i in range(rings):
            tg = c[min(i + 1, rings - 1)] - c[max(i - 1, 0)]
            tg /= np.linalg.norm(tg)
            a = np.array([0.0, 1.0, 0.0]) - tg * tg[1]
            a /= np.linalg.norm(a)
            b = np.cross(a, tg)
            q = np.linspace(0, 2 * math.pi, n, endpoint=False)
            cq, sq = np.cos(q), np.sin(q)
            k = (np.abs(cq) ** power + np.abs(sq) ** power) ** (-1 / power)
            r = 1.0 + 0.0 * q
            if wrinkle:
                r = r + wrinkle * (N.fbm(q * fq[0] / 6.28 * 2 + 3, np.full(n, t[i] * fq[1]), 4)) * 2.2
            out.append([tuple(c[i] + a * (w[i] * k[j] * cq[j] * r[j]) + b * (d[i] * k[j] * sq[j] * r[j])) for j in range(n)])
        loft(name, out, m, parent=p, smooth=179)
    cloth_, jean, hair, skin = M["stand hoodie"], M["stand jeans"], M["stand hair"], M["stand skin"]
    body("torso", [(-0.02, 0, -0.03), (-0.035, 0, 0.05), (-0.045, 0, 0.16), (-0.035, 0, 0.28), (0.0, 0, 0.40), (0.035, 0, 0.485), (0.065, 0, 0.54), (0.090, 0, 0.580), (0.105, 0, 0.605)],
         [0.188, 0.198, 0.188, 0.190, 0.203, 0.205, 0.168, 0.098, 0.064], [0.140, 0.150, 0.142, 0.140, 0.138, 0.124, 0.098, 0.074, 0.060], cloth_, wrinkle=0.030, fq=(4.0, 15.0))
    for sy in (-1, 1):
        body("sleeve", [(0.030, sy * 0.155, 0.505), (0.035, sy * 0.205, 0.455), (0.060, sy * 0.238, 0.36), (0.105, sy * 0.250, 0.25), (0.185, sy * 0.225, 0.195), (0.30, sy * 0.130, 0.245), (0.375, sy * 0.070, 0.300)],
             [0.060, 0.078, 0.072, 0.066, 0.060, 0.050, 0.042], [0.060, 0.080, 0.072, 0.066, 0.058, 0.048, 0.040], cloth_, n=36, rings=40, power=2.1, wrinkle=0.060, fq=(3.0, 22.0))
        body("hand", [(0.370, sy * 0.072, 0.300), (0.405, sy * 0.050, 0.325), (0.425, sy * 0.030, 0.352)], [0.030, 0.036, 0.018], [0.022, 0.026, 0.014], skin, n=20, rings=10, power=2.0)
        body("thigh", [(-0.05, sy * 0.095, 0.045), (0.16, sy * 0.115, 0.062), (0.36, sy * 0.140, 0.060), (0.435, sy * 0.145, 0.020), (0.445, sy * 0.145, -0.08), (0.430, sy * 0.145, -0.38)],
             [0.088, 0.086, 0.074, 0.070, 0.064, 0.058], [0.080, 0.078, 0.068, 0.066, 0.062, 0.058], jean, n=32, rings=34, power=2.1, wrinkle=0.035, fq=(3.0, 14.0))
        body("shoe", [(0.37, sy * 0.145, -0.415), (0.43, sy * 0.145, -0.415), (0.60, sy * 0.150, -0.440)], [0.036, 0.046, 0.030], [0.030, 0.044, 0.022], M["dark plastic"], n=24, rings=14, power=2.4)
    # the hood lies on his back in two soft folds
    for w, path in ((0.052, [(0.150, 0.095, 0.580), (0.075, 0.128, 0.575), (0.000, 0.108, 0.560), (-0.045, 0.045, 0.545), (-0.050, -0.045, 0.545), (0.000, -0.108, 0.560), (0.075, -0.128, 0.575), (0.150, -0.095, 0.580)]),
                    (0.046, [(0.060, 0.140, 0.530), (-0.020, 0.125, 0.505), (-0.075, 0.062, 0.470), (-0.088, 0.0, 0.452), (-0.075, -0.062, 0.470), (-0.020, -0.125, 0.505), (0.060, -0.140, 0.530)])):
        k = len(path)
        r = [w * (0.55 + 0.45 * math.sin(math.pi * j / (k - 1))) for j in range(k)]
        tb = tube("hood", path, r, cloth_, bend=0.05, seg=22, parent=p)
        del tb
    head = holder("head", (0.158, 0, 0.700), 0, p)
    head.rotation_euler.y = math.radians(27)
    import bmesh
    for name, loc, size, m in (("skull", (0.006, 0, 0.0), (0.096, 0.076, 0.116), skin), ("hair", (-0.010, 0, 0.022), (0.100, 0.083, 0.108), hair), ("nape", (-0.045, 0, -0.030), (0.056, 0.066, 0.060), hair),
                               ("ear", (0.006, 0.079, -0.006), (0.019, 0.010, 0.032), skin), ("ear", (0.006, -0.079, -0.006), (0.019, 0.010, 0.032), skin)):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
        V = np.array([v.co for v in bm.verts])
        F = [tuple(v.index for v in f.verts) for f in bm.faces]
        bm.free()
        if m is hair:
            q = np.arctan2(V[:, 1], V[:, 0])
            V *= (1 + 0.035 * N.fbm(q * 5.0 + 2, V[:, 2] * 2.0, 4) + 0.020 * N.fbm(q * 22.0, V[:, 2] * 3.0, 3))[:, None]
        mesh(name, V * np.array(size), F, m, smooth=179, parent=head, loc=loc)
    body("neck", [(0.075, 0, 0.560), (0.105, 0, 0.610), (0.135, 0, 0.665)], [0.060, 0.056, 0.058], [0.058, 0.056, 0.060], skin, n=28, rings=12, power=2.0)
    if phone:
        ph = rbox("phone", (0.072, 0.150, 0.008), (0.40, 0, 0.37), M["dark plastic"], 0.006, 3, parent=p)
        ph.rotation_euler = (0, math.radians(-52), math.radians(90))
    return p


def monitor(loc, rz=0.0):
    """A patient monitor on a wall arm, switched off. Faces -y."""
    p = holder("monitor", loc, rz)
    rbox("monitor wall plate", (0.070, 0.012, 0.18), (0, 0.300, 0.0), M["grey enamel"], 0.003, 2, parent=p)
    tube("monitor arm", [(0, 0.29, 0.0), (0.06, 0.16, 0.0), (0.0, 0.075, 0.0)], 0.014, M["grey enamel"], bend=0.03, parent=p, seg=14)
    lathe("arm joint", [(0, -0.028), (0.020, -0.027), (0.022, -0.022), (0.022, 0.022), (0.020, 0.027), (0, 0.028)], M["dark plastic"], 24, parent=p, loc=(0.0, 0.080, 0.0))
    rings = [[(x, y, z) for x, z in round_rect(w, h, 0.016, 6)] for y, w, h in ((0.062, 0.26, 0.20), (0.055, 0.285, 0.222), (0.008, 0.315, 0.250), (-0.002, 0.318, 0.253), (-0.008, 0.310, 0.245))]
    loft("monitor case", rings[::-1], M["white plastic"], parent=p, smooth=40)
    rbox("monitor bezel", (0.296, 0.004, 0.231), (0, -0.0085, 0), M["dark plastic"], 0.002, 2, parent=p)
    rbox("monitor screen", (0.262, 0.002, 0.180), (0, -0.0112, 0.016), M["dark screen"], 0.0006, 1, parent=p)
    for k in range(6):
        rbox("monitor key", (0.020, 0.003, 0.009), (-0.10 + 0.040 * k, -0.0115, -0.098), M["grey plastic"], 0.001, 2, parent=p)
    rbox("monitor lamp", (0.005, 0.002, 0.003), (0.128, -0.0118, -0.098), M["standby"], 0, parent=p)
    rng = np.random.RandomState(4)
    for k in range(3):                                                              # its leads, looped over a hook
        x = -0.12 + 0.02 * k
        a = rng.uniform(0.28, 0.44)
        tube("lead", [(x, 0.02, -0.125), (x - 0.01, -0.02, -0.18), (x - 0.02 - 0.03 * k, 0.03, -0.125 - a), (x + 0.07, 0.05, -0.15 - a * 0.86), (x + 0.05 + 0.01 * k, 0.04, -0.14)], 0.0024, M[("grey plastic", "dark plastic", "grey plastic")[k]], bend=0.07, parent=p, seg=8)
    return p


def kidney(loc, rz=0.0):
    """Two pressed-pulp dishes, one in the other."""
    p = holder("kidney dish", loc, rz)
    for k in range(2):
        n = 56
        rings = []
        for z, e in ((0.0, 0.80), (0.006, 0.84), (0.040, 1.0), (0.043, 1.05), (0.040, 1.055), (0.034, 0.965), (0.006, 0.79), (0.003, 0.74)):
            ring = []
            for j in range(n):
                q = 2 * math.pi * j / n
                x, y = 0.122 * math.cos(q) * e, 0.060 * math.sin(q) * e
                y += 0.040 * (1 - (x / 0.125) ** 2) * (1.0 if True else 0) - 0.030
                ring.append((x, y, z + 0.012 * k))
            rings.append(ring)
        o = loft("pulp", rings, M["pulp grey"], parent=p, smooth=60)
        o.location = (0.002 * k, 0.003 * k, 0)
    return p


def stool(loc, rz=0.0):
    p = holder("stool", loc, rz)
    lathe("stool seat", [(0, 0.492), (0.120, 0.494), (0.158, 0.486), (0.168, 0.466), (0.164, 0.442), (0.150, 0.434), (0, 0.434)], M["mattress vinyl"], 56, parent=p, smooth=60)
    tube("stool post", [(0, 0, 0.12), (0, 0, 0.44)], 0.014, M["chrome"], parent=p, seg=16)
    lathe("stool sleeve", [(0, 0.09), (0.026, 0.09), (0.028, 0.10), (0.024, 0.26), (0, 0.26)], M["dark plastic"], 24, parent=p)
    for k in range(5):
        a = math.radians(72 * k)
        c, s = math.cos(a), math.sin(a)
        tube("stool leg", [(0.02 * c, 0.02 * s, 0.105), (0.14 * c, 0.14 * s, 0.085), (0.24 * c, 0.24 * s, 0.065)], [0.016, 0.013, 0.010], M["stainless"], parent=p, seg=12)
        for d in (-0.011, 0.011):
            lathe("stool wheel", [(0, -0.007), (0.020, -0.007), (0.0245, -0.004), (0.0245, 0.004), (0.020, 0.007), (0, 0.007)], M["dark plastic"], 24, parent=p, loc=(0.24 * c - d * s, 0.24 * s + d * c, 0.0245), rot=(math.pi / 2, 0, a))
    return p


def cabinet(loc, rz=0.0):
    """A small steel ward cabinet on castors: two drawers, a tray top. Faces -y."""
    p = holder("cabinet", loc, rz)
    w, d = 0.46, 0.42
    span("cabinet body", (-w / 2, w / 2), (-d / 2, d / 2), (0.11, 0.80), M["white enamel"], 0.008, 3, p)
    for z0, z1 in ((0.655, 0.785), (0.510, 0.645), (0.125, 0.500)):
        span("cabinet front", (-w / 2 + 0.012, w / 2 - 0.012), (-d / 2 - 0.016, -d / 2 + 0.002), (z0, z1), M["door paint"], 0.004, 3, p)
        tube("cabinet handle", [(-0.07, -d / 2 - 0.014, z1 - 0.040), (-0.07, -d / 2 - 0.042, z1 - 0.040), (0.07, -d / 2 - 0.042, z1 - 0.040), (0.07, -d / 2 - 0.014, z1 - 0.040)], 0.0045, M["chrome"], bend=0.012, parent=p, seg=10)
    for a, b, c, e in ((-w / 2, w / 2, d / 2 - 0.006, d / 2), (-w / 2, -w / 2 + 0.006, -d / 2, d / 2), (w / 2 - 0.006, w / 2, -d / 2, d / 2)):
        span("cabinet lip", (a, b), (c, e), (0.79, 0.845), M["white enamel"], 0.002, 2, p)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube("cabinet stem", [(sx * 0.19, sy * 0.17, 0.05), (sx * 0.19, sy * 0.17, 0.115)], 0.007, M["chrome"], parent=p, seg=10)
            lathe("cabinet wheel", [(0, -0.010), (0.024, -0.010), (0.029, -0.006), (0.029, 0.006), (0.024, 0.010), (0, 0.010)], M["dark plastic"], 28, parent=p, loc=(sx * 0.19 + 0.012, sy * 0.17, 0.029), rot=(0, math.pi / 2, 0.3 * sx))
    return p


def extra_mats():
    import hospital_bay_mats as mats
    from hospital_bay_kit import Mat
    mats.plastic("trolley grey", (0.300, 0.350, 0.352), 0.40, 0.35, 500.0, dirt=0.35)
    mats.metal("chair steel", (0.42, 0.44, 0.44), 0.30, dull=0.28)
    mats.cotton("stand hoodie", (0.070, 0.082, 0.066), 1.5, 0.0)
    mats.cotton("stand jeans", (0.030, 0.045, 0.085), 0.8, 0.0)
    mats.plastic("stand hair", (0.018, 0.014, 0.011), 0.62, 0.9, 420.0, dirt=0.0)
    mats.plastic("stand skin", (0.420, 0.270, 0.200), 0.55, 0.15, 500.0, dirt=0.0)
    mats.plastic("glove", (0.16, 0.30, 0.52), 0.55, 0.2, through=0.2, dirt=0.0)
    mats.plastic("bin bag", (0.55, 0.50, 0.035), 0.30, 0.15, 60.0, dirt=0.05)
    g = Mat("exam glow")
    e = g.n("ShaderNodeEmission")
    g.put(e.inputs["Color"], (0.80, 1.00, 0.88))
    g.put(e.inputs["Strength"], 12.0)
    g.surface(e.outputs[0])
    g.m.cycles.emission_sampling = "NONE"
    m = Mat("standby", (0.0, 0.0, 0.0), 0.4)
    m.set(emit=(1.0, 0.10, 0.02), emit_k=0.9)
    m.m.cycles.emission_sampling = "NONE"


def build():
    extra_mats()
    trolley("trolley", (-1.26, 5.31, 0), -6.0, rails=("either", False), iv=False)             # no drip pole: it would cross the clock
    trolley("parked trolley", (2.06, 9.35, 0), 1.5, made=False, rails=(True, True), iv=False)
    chair("chair a", (-2.06, 2.80, 0), 4.0)
    chair("chair b", (-1.44, 2.76, 0), -9.0)
    sharps((-0.760, 6.416, 1.035))
    dispenser((0.0, 0.0, 0.0), 0, "gloves").location = (-0.20, 6.50, 1.30)
    g = dispenser((0, 0, 0), -90, "gel")
    g.location = (0.20, 4.30, 1.18)
    dispenser((0.32, 4.72, 1.20), 90, "gel")                                         # and one on the corridor's side, where everybody passes
    pedal_bin((-0.10, 6.02, 0), -90)
    only("monitor", monitor((-2.12, 6.18, 1.70), 14))
    cabinet((-2.33, 5.60, 0), 90)
    kidney((-2.34, 5.52, 0.800), 62)
    stool((-0.02, 5.10, 0), 20)
    drip_stand((2.16, 12.90, 0), 15)
    exam_lamp()
    sitter()
    people()
    # a lamp somebody left on standby is the only red thing here: the monitor's; it belongs to the cool group by default
