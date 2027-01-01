"""Wear, marks and age, place by place. The tools are in surface.py; each function here says where hands, shoes, trolleys, beds and weather really go.

A mark belongs to one thing: no box reaches from a wall to a table. Nothing is added as an object, nothing glows, nothing runs in red or brown.
"""
from drive_night_nodes import S

from detail import surface_ground
from detail.surface import DUST, FILLER, GREASE, RUBBER, WHITE_OLD, Marks, worn  # noqa: E402

ZINC, OLD_WHITE, GREY = (0.33, 0.34, 0.34), (0.47, 0.47, 0.44), (0.060, 0.060, 0.060)
SOLE = (0.050, 0.050, 0.050)


# ---------------------------------------------------------------- what several places share
def every(T, x, step, at, r=(0.04, 0.18)):
    """1 at a place that comes again every step metres along x (door pulls in a row), falling off to both sides."""
    return (T.math("MODULO", x + 100.0 * step, step) - at).abs().ramp(r[0], r[1], 1.0, 0.0)


def core(T, r=0.0025, much=1.0, color=(0.115, 0.078, 0.048)):
    """Laminate: where the edge has been knocked its brown paper core shows, a thin broken line."""
    return T.lay(T.edge(r) * T.broken(6.0, 110.0).ramp(0.50, 0.58) * much, color=color, rough=0.7, coat=0.0)


def streaks(T, a=0.58, b=0.70, along=(0.12, 0.12, 5.0), scale=9.0):
    """Long thin rubs, lying: what beds, trolleys and chair backs leave on a wall rail."""
    return T.noise(T.warp(T.stretch(T.pos(), along), 0.02, 3.0), scale, 5, 0.68).ramp(a, b)


def chipped(T, metal=ZINC, r=0.003, much=1.0, a=0.56):
    """Painted steel: the coat is gone in small bits along edges; grey metal under it, never rust."""
    return T.lay(T.edge(r) * T.broken(7.0, 95.0).ramp(a, a + 0.05) * much, color=metal, rough=0.42, metal=0.6, coat=0.0)


def pale_zinc(T, z0=0.0, top=0.5, much=0.5):
    """Galvanised steel that stands on a damp floor: dull, with a pale bloom low down."""
    z = T.xyz()[2]; k = ((z - z0) / top + (T.broken(6.0, 60.0) - 0.5) * 1.3).ramp(0.1, 1.0, 1.0, 0.0) * much
    return T.lay(k, color=(0.40, 0.41, 0.40), rough=0.75, metal=0.15)


def salt(T, z0, top=0.75, much=0.5, spare=None):
    """Brick near the ground: pale salt in clouds where the wall dries out, a lost corner here and there, green in the shade of the foot.
    spare: (middle, half sizes) of a place that is looked after: no green there, and half of the rest."""
    if spare: free = T.ball(*spare).ramp(0.0, 0.5, 1.0, 0.0); green, much = free * much, (free * 0.5 + 0.5) * much
    else: green = much
    z = T.xyz()[2] - z0; n = T.noise(T.pos(), 2.2, 5, 0.66); fine = T.noise(T.pos(), 90.0, 3, 0.7)
    band = z.ramp(0.05, 0.28) * z.ramp(0.45 * top, top, 1.0, 0.0)
    T.lay(band * n.ramp(0.44, 0.62) * fine.ramp(0.28, 0.66) * much, color=(0.46, 0.45, 0.42), rough=0.95)
    T.lay(z.ramp(0.0, 0.30, 1.0, 0.0) * n.ramp(0.36, 0.60) * 0.55 * green, color=(0.060, 0.070, 0.036), rough=0.9)
    e = T.edge(0.007) * T.broken(7.0, 60.0).ramp(0.50, 0.60)
    return T.lay(e * 0.75 * much, tint=(1.45, 1.38, 1.30), rough=0.95, height=e * -1.0, depth=0.002)


# ---------------------------------------------------------------- outside
def drive_night(cam=None):
    """The street and the drive by their ground; our house by its weather."""
    surface_ground.drive_night(cam)
    brick, render, sill, frame, paint, bins, post, kerb, wood = (worn(n) for n in ("brick red", "render #C9C3B4", "sill", "upvc #D9DBD7", "paint #16382F", ("plastic #1E3A2C", "plastic #35383B", "plastic #5B2E20"), "painted metal #2A2D31", "kerb", ("timber #5E5145", "timber #564A3E")))
    for T in brick: salt(T, 0.18, 0.95, 0.8, spare=((4.10, -5.7, 0.35), (2.2, 1.2, 1.0)))                     # the low wall where people leave flowers
    for T in render: T.lay(T.noise(T.stretch(T.pos(), (1.0, 1.0, 0.14)), 5.0, 5, 0.66).ramp(0.50, 0.72) * 0.30, tint=(0.66, 0.68, 0.62))
    for T in sill: T.lay(T.up().ramp(0.5, 0.9) * T.broken(7.0, 70.0).ramp(0.35, 0.60) * 0.65, color=(0.075, 0.080, 0.055), rough=0.9)
    for T in frame: T.yellow(0.5).lay(T.nook(0.012) * 0.8, color=(0.10, 0.105, 0.085), rough=0.85)
    for T in paint:
        z = T.xyz()[2]; T.dusty(0.012, 0.8, color=(0.10, 0.105, 0.09)).lay((z - 0.33).ramp(0.03, 0.55, 1.0, 0.0) * T.broken(5.0, 60.0).ramp(0.35, 0.65) * 0.45, color=(0.13, 0.13, 0.115), rough=0.7)
    for T in bins: T.scratched(0.35, 500.0).lay(T.edge(0.006) * T.broken().ramp(0.42, 0.6) * 0.6, color=(0.17, 0.175, 0.165), rough=0.7)
    for T in post: chipped(T, much=0.9).lay((T.xyz()[2] - 0.02).ramp(0.02, 0.45, 1.0, 0.0) * 0.5, color=(0.10, 0.10, 0.085), rough=0.85)
    for T in kerb: T.lay((1.0 - T.up()).ramp(0.3, 0.7) * streaks(T, 0.52, 0.66, (0.25, 0.25, 3.0), 7.0) * 0.6, color=RUBBER, rough=0.6)
    for T in wood: T.lay(T.xyz()[2].ramp(0.05, 0.9, 1.0, 0.15) * T.noise(T.pos(), 3.1, 5, 0.65).ramp(0.42, 0.62) * 0.5, color=(0.058, 0.074, 0.040), rough=0.9)
    M = Marks(); wall = ("brick red", "mortar")
    for k, x in enumerate((-0.285, 2.085)): M.put("drip", (x, 0.0, 0.70), (0.16, 0.66), (0, -1, 0), wall, (0.035, 0.040, 0.030), seed=3 + k, thick=0.03, much=0.8)
    M.put("scuff", (-1.98, 0.085, 0.50), (0.42, 0.16), (0, -1, 0), ("paint #16382F",), (0.16, 0.17, 0.155), seed=7, thick=0.05)
    M.put("grime", (-1.64, 0.085, 1.36), (0.20, 0.34), (0, -1, 0), ("paint #16382F",), (0.055, 0.060, 0.052), seed=8, thick=0.05)
    M.lay([T for g in (brick, worn("mortar"), render, sill, frame, paint, bins, post, kerb, wood) for T in g])


def pavement(cam=None):
    """An older terrace: salt low on the brick, tyres on the kerb, chips on the lamp column."""
    surface_ground.pavement(cam)
    for T in worn("brick") + worn("coursed brick"): salt(T, 0.06, 0.95, 0.8).done()
    for T in worn("lamp column"): chipped(T, much=0.9).lay((T.xyz()[2] - 0.07).ramp(0.02, 0.5, 1.0, 0.0) * 0.5, color=(0.10, 0.10, 0.085), rough=0.85).done()
    for T in worn("granite kerb"): T.lay((1.0 - T.up()).ramp(0.3, 0.7) * streaks(T, 0.50, 0.64, (0.25, 0.25, 3.0), 7.0) * 0.6, color=RUBBER, rough=0.6).done()
    for T in worn("door white") + worn("door blue") + worn("door green") + worn("upvc"): T.lay(T.nook(0.014) * 0.7, color=(0.09, 0.095, 0.075), rough=0.85).done()


# ---------------------------------------------------------------- where people work
def lockers(cam=None):
    """Storage units: trolleys and boxes knock everything up to the knee, hands always take the same pull."""
    Y0, PITCH = -2.6, 1.24
    floor, door, galv, bright, steel, plate, rubber = (worn(n) for n in ("concrete floor", "locker door", "=galvanised", "galvanised bright", ("partition steel", "header steel"), "number plate", "tyre rubber"))
    for T in floor:
        x = T.xyz()[0].abs(); n = T.broken(3.0, 60.0)
        T.lay(((x - 0.80).abs() + (n - 0.5) * 0.10).ramp(0.02, 0.17, 1.0, 0.0) * 0.75, color=(0.045, 0.043, 0.038), rough=0.92)                       # what the broom leaves along the doors
        T.lay((x - 0.34).abs().ramp(0.06, 0.24, 1.0, 0.0) * streaks(T, 0.50, 0.66, (5.0, 0.10, 1.0), 8.0) * 0.45, color=RUBBER, gloss=-0.14)            # the way of the wheels
    for T in door:
        x, y, z = T.xyz(); off = T.fmix(x.ramp(-0.01, 0.01), 0.975, 0.265); s = T.math("MODULO", y - Y0 + 12.4, PITCH)
        T.dusty(0.022, 0.8, color=(0.12, 0.125, 0.12))
        ridge = T.edge(0.022) * T.broken(6.0, 80.0)
        T.lay((ridge + z.ramp(0.15, 0.85, 0.14, 0.0)).ramp(0.44, 0.58) * 0.8, color=(0.20, 0.235, 0.235), rough=0.5, metal=0.35)                         # paint worn to the primer along the ridges, mostly low
        T.lay((s - off).abs().ramp(0.05, 0.20, 1.0, 0.0) * (z - 0.86).abs().ramp(0.12, 0.34, 1.0, 0.0) * T.broken(9.0, 48.0).ramp(0.28, 0.62) * 0.75, color=(0.020, 0.030, 0.032), rough=0.26)
        T.lay(z.ramp(0.05, 0.55, 1.0, 0.0) * T.broken(4.0, 40.0).ramp(0.36, 0.64) * 0.5, color=(0.085, 0.085, 0.078), rough=0.8)
    for T in galv: pale_zinc(T, 0.0, 0.45, 0.55).scratched(0.5).lay(T.nook(0.015) * 0.6, color=(0.050, 0.050, 0.046), rough=0.85, metal=0.0)
    for T in bright: T.scratched(0.6)
    for T in steel:
        z = T.xyz()[2]; T.dusty(0.02, 0.6); chipped(T, r=0.004, much=0.8)
        T.lay((z - 0.52).abs().ramp(0.16, 0.44, 1.0, 0.0) * streaks(T, 0.55, 0.68, (0.25, 0.25, 4.0), 11.0) * 0.7, color=GREY, rough=0.55)               # handles of trolleys and corners of boxes
        T.low(0.0, 0.30, 0.55, color=(0.060, 0.058, 0.052))
    for T in plate: T.dusty(0.008, 0.6)
    M = Marks(); on, r, g = ("locker door",), (-1, 0, 0), ("partition steel",)
    for k, (y, z, w, h, t) in enumerate(((4.05, 0.46, 0.62, 0.12, 4), (4.42, 0.28, 0.44, 0.14, -3), (3.02, 0.40, 0.50, 0.12, -5), (5.42, 0.44, 0.60, 0.12, 3))):
        M.put("scrape", (0.806, y, z), (w, h), r, on, (0.19, 0.225, 0.225), turn=t, deep=0.0012, seed=20 + k, thick=0.03)
    for k, y in enumerate((3.675, 4.79, 3.54)): M.put("scuff", (0.815, y, 0.40 + 0.09 * k), (0.11, 0.26), r, g, SOLE, seed=30 + k, thick=0.03)
    for k, (x, y, a) in enumerate(((0.30, 4.30, 62), (0.05, 3.72, 84), (-0.20, 5.10, 97), (0.42, 2.55, 74))): M.put("scuff", (x, y, 0.0), (0.95, 0.10), (0, 0, 1), ("concrete floor",), (0.020, 0.020, 0.021), turn=a, seed=40 + k, much=0.9)
    M.lay([T for q in (floor, door, galv, bright, steel, plate, rubber) for T in q])


def teaching_lab(cam=None):
    """Thirty students an hour: bags along the benches, feet on the rail, a top rubbed pale along its edge, a board never wiped clean."""
    top, board, seat, pipe, floor, wallx, wally, alu, black, frame, teal = (worn(n) for n in ("bench top", "cupboard", "stool seat", "steel", "lab floor", "lab wall x", "lab wall y", "alu", "black plastic", "frame white", "tray teal"))
    for T in top:
        T.lay(T.edge(0.006) * T.broken(6.0, 90.0).ramp(0.48, 0.60) * 0.85, color=(0.155, 0.155, 0.150), rough=0.6)
        k = T.noise(T.warp(T.stretch(T.pos(), (1.0, 0.05, 1.0)), 0.01, 20), 500.0, 1, 0.5).ramp(0.67, 0.73).max(T.noise(T.warp(T.stretch(T.pos(), (0.05, 1.0, 1.0)), 0.01, 17), 420.0, 1, 0.5).ramp(0.68, 0.74))
        T.lay(k * T.noise(T.pos(), 4.0, 3).ramp(0.36, 0.62) * 0.6, color=(0.135, 0.135, 0.130), gloss=k * 0.2)
        T.dusty(0.02, 0.5)
    for T in board:
        x, y, z = T.xyz(); core(T, 0.0030, 0.95)
        T.lay(every(T, y, 0.536, 0.265) * (z - 0.815).abs().ramp(0.03, 0.11, 1.0, 0.0) * T.broken(9.0, 48.0).ramp(0.25, 0.60) * 0.6, color=GREASE, rough=0.30)   # fingers at the drawer pulls
        T.lay(z.ramp(0.06, 0.42, 1.0, 0.0) * T.broken(4.0, 36.0).ramp(0.40, 0.64) * 0.6, color=(0.062, 0.060, 0.056), gloss=0.1); T.dusty(0.02, 0.5)
    for T in seat:
        p = T.sep(S(T, T.n("ShaderNodeTexCoord").outputs["Object"])); r = (p[0] * p[0] + p[1] * p[1]).sqrt()
        T.lay(r.ramp(0.05, 0.14, 1.0, 0.0) * 0.75, gloss=-0.14, tint=(0.88, 0.86, 0.86)); T.lay(r.ramp(0.142, 0.160) * T.broken(9.0, 90.0).ramp(0.44, 0.58) * 0.8, color=(0.26, 0.165, 0.155), rough=0.75)
        k = T.noise(T.warp(T.stretch(T.pos(), (1.0, 0.06, 1.0)), 0.02, 12), 380.0, 1, 0.5).ramp(0.66, 0.73); T.lay(k * 0.45, color=(0.25, 0.16, 0.15), gloss=k * 0.15)
    for T in pipe: T.scratched(0.7).lay(T.nook(0.01) * 0.6, color=(0.05, 0.05, 0.046), rough=0.85, metal=0.0)
    for T in floor: T.lay(T.nook(0.07) * T.broken(6.0, 80.0).ramp(0.30, 0.60) * 0.75, color=(0.050, 0.050, 0.046), rough=0.85)
    for T in wallx + wally:
        z = T.xyz()[2]; T.low(0.10, 0.34, 0.5, color=(0.11, 0.12, 0.115)).lay((z - 0.66).abs().ramp(0.05, 0.16, 1.0, 0.0) * streaks(T, 0.55, 0.67, (0.3, 0.3, 4.0), 9.0) * 0.55, color=(0.30, 0.33, 0.32), rough=0.7)     # stools pushed against it
    for T in alu: T.scratched(0.7)
    for T in black: T.dusty(0.02, 0.9, color=(0.16, 0.16, 0.15), grime=(0.10, 0.098, 0.088)).low(0.0, 0.14, 0.45, color=(0.14, 0.14, 0.13))
    for T in frame: T.yellow(0.4).dusty(0.015, 0.7); T.knocked(0.004, 0.35)
    for T in teal: T.dusty(0.01, 0.5)
    M = Marks(); up = (0, 0, 1); face = worn("board face")
    for k, (x, z, w, h, t) in enumerate(((-0.42, 1.60, 0.84, 0.46, 9), (0.56, 1.46, 0.90, 0.42, -6), (0.10, 1.84, 0.70, 0.34, 4))): M.put("wipe", (x, 7.17, z), (w, h), (0, -1, 0), ("board face",), (0.36, 0.40, 0.45), turn=t, seed=60 + k, much=0.55)
    for k, (x, y, a) in enumerate(((1.30, 2.50, 20), (0.95, 3.35, 110), (1.62, 1.60, 64), (1.10, 1.20, 150))): M.put("scuff", (x, y, 0.0), (0.50, 0.12), up, ("lab floor",), (0.022, 0.022, 0.023), turn=a, seed=70 + k)
    for k, y in enumerate((0.9, 2.3, 3.6)): M.put("scuff", (0.014, y, 0.34), (0.50, 0.20), (1, 0, 0), ("cupboard",), SOLE, seed=80 + k)
    M.put("dents", (-2.35, 7.18, 0.50), (0.10, 0.50), (0, -1, 0), ("cupboard",), (0.115, 0.078, 0.048), seed=84, deep=0.002)
    M.lay([T for q in (top, board, seat, pipe, floor, wallx, wally, alu, black, frame, teal, face) for T in q])


def hospital_bay(cam=None):
    """Wiped every day, so no dirt: but beds are pushed through it day and night, and everything at their height is knocked."""
    vin, rail, guard, side, back, door, inox, skirt, enamel, chrome, mat, floor, trol = (worn(n) for n in (("vinyl x", "vinyl y"), "rail plastic", "grey plastic", ("wall bay side", "wall right", "wall hall"), "wall bay back", "door paint", "stainless", "skirting", ("white enamel", "grey enamel"), "chrome", "mattress vinyl", "floor vinyl", "trolley grey"))
    for T in rail: T.lay(streaks(T, 0.50, 0.60, (0.10, 0.10, 6.0), 12.0) * 0.75, color=(0.135, 0.145, 0.150), rough=0.62).lay(streaks(T, 0.60, 0.66, (0.16, 0.16, 9.0), 10.0) * 0.7, color=(0.42, 0.45, 0.45), rough=0.7)
    for T in vin:
        z = T.xyz()[2]; T.lay((z - 0.62).abs().ramp(0.07, 0.19, 1.0, 0.0) * streaks(T, 0.55, 0.66, (0.16, 0.16, 5.0), 9.0) * 0.6, color=(0.27, 0.33, 0.33), rough=0.7)        # bed frames
        T.lay((z - 0.20).abs().ramp(0.04, 0.13, 1.0, 0.0) * streaks(T, 0.58, 0.68, (0.2, 0.2, 5.0), 10.0) * 0.6, color=SOLE, rough=0.6)                                     # castors
    for T in guard: T.lay(T.xyz()[2].ramp(1.30, 1.36, 1.0, 0.0) * streaks(T, 0.48, 0.60, (1.0, 1.0, 1.6), 16.0) * 0.65, color=(0.055, 0.058, 0.062), rough=0.6).lay(T.edge(0.006) * T.broken(6.0, 70.0).ramp(0.44, 0.58) * 0.5, color=(0.40, 0.42, 0.42), rough=0.7)
    for T in side: T.knocked(0.010, 0.55, under=(0.62, 0.61, 0.56), wood=(0.58, 0.56, 0.50))
    for T in back: T.lay((T.xyz()[2] - 1.16).abs().ramp(0.03, 0.10, 1.0, 0.0) * streaks(T, 0.56, 0.66, (0.2, 0.2, 5.0), 9.0) * 0.5, color=(0.16, 0.17, 0.155), rough=0.6)
    for T in door: chipped(T, (0.42, 0.41, 0.36), 0.004, 0.9, 0.52).lay((T.xyz()[2] - 0.62).abs().ramp(0.06, 0.24, 1.0, 0.0) * streaks(T, 0.55, 0.66, (0.2, 0.2, 5.0), 9.0) * 0.55, color=(0.27, 0.30, 0.30), rough=0.7)
    for T in inox: T.scratched(0.8)
    for T in chrome: T.scratched(0.35)
    for T in skirt: T.lay(streaks(T, 0.52, 0.64, (0.2, 0.2, 4.0), 10.0) * 0.55, color=(0.13, 0.135, 0.135), rough=0.65)
    for T in enamel: chipped(T, (0.17, 0.175, 0.18), 0.0035, 0.9, 0.55)
    for T in trol: T.scratched(0.45, 600.0).lay(T.edge(0.006) * T.broken(6.0, 70.0).ramp(0.46, 0.6) * 0.55, color=(0.40, 0.41, 0.41), rough=0.6)
    for T in mat: T.lay(T.noise(T.warp(T.pos(), 0.03, 9), 34.0, 4, 0.7).ramp(0.55, 0.66) * 0.35, gloss=0.16)
    for T in floor: T.lay(T.nook(0.045) * 0.35, color=(0.10, 0.105, 0.10), rough=0.8)
    M = Marks(); S0 = (0, -1, 0); lr, ll = (-1, 0, 0), (1, 0, 0)
    M.put("scrape", (-0.62, 6.50, 0.665), (0.80, 0.13), S0, ("vinyl x",), (0.34, 0.41, 0.41), turn=2, deep=0.0012, seed=3).put("scrape", (-1.95, 6.50, 0.63), (0.60, 0.12), S0, ("vinyl x",), (0.34, 0.41, 0.41), turn=-3, deep=0.0012, seed=4)
    M.put("scrape", (0.31, 4.35, 0.66), (0.95, 0.14), ll, ("vinyl y",), (0.34, 0.41, 0.41), turn=2, deep=0.0012, seed=5).put("scrape", (0.31, 5.55, 0.60), (0.70, 0.12), ll, ("vinyl y",), SOLE, turn=-3, seed=6)
    M.put("dents", (0.255, 3.198, 1.62), (0.11, 0.60), S0, ("wall bay side",), (0.60, 0.59, 0.54), deep=0.003, seed=7, thick=0.02).put("scrape", (0.20, 3.95, 1.16), (0.60, 0.10), lr, ("wall bay side",), (0.17, 0.18, 0.165), turn=3, seed=8)
    for k, (x, y, a) in enumerate(((0.10, 3.60, 38), (0.00, 3.75, 41), (1.15, 4.90, 86), (1.62, 5.60, 92), (-0.35, 2.60, 20))): M.put("scuff", (x, y, 0.0), (1.10, 0.09), (0, 0, 1), ("floor vinyl",), (0.060, 0.062, 0.062), turn=a, seed=10 + k, much=0.6)
    for k in range(2): M.put("tape", (-0.44 + 0.02 * k, 6.5, 1.52 - 0.20 * k), (0.07, 0.022), S0, ("wall bay back",), (0.30, 0.30, 0.26), OLD_WHITE, turn=(2, -5)[k], seed=20 + k)
    M.lay([T for q in (vin, rail, guard, side, back, door, inox, skirt, enamel, chrome, mat, floor, trol) for T in q])


# ---------------------------------------------------------------- where people live
def her_kitchen(cam=None):
    """Loved and used, never shabby: wood polished by sleeves, one old ring, the cupboard by the sink opened ten times a day."""
    table, legs, door, cold, hot, frame, top, knit = (worn(n) for n in ("table top lie", "table leg up", "teal laminate", "fridge enamel", "cooker enamel", "window plastic", "worktop", ("oat knit", "oat rib")))
    for T in table:
        T.lay(T.edge(0.007) * T.broken(6.0, 60.0).ramp(0.36, 0.60) * 0.55, tint=(1.30, 1.24, 1.12), gloss=-0.10)
        k = T.noise(T.warp(T.stretch(T.pos(), (1.0, 0.05, 1.0)), 0.01, 20), 430.0, 1, 0.5).ramp(0.68, 0.74).max(T.noise(T.warp(T.stretch(T.pos(), (0.05, 1.0, 1.0)), 0.01, 17), 380.0, 1, 0.5).ramp(0.69, 0.75))
        T.lay(k * T.noise(T.pos(), 5.0, 3).ramp(0.38, 0.62) * T.up().ramp(0.8, 0.95) * 0.45, tint=(1.45, 1.38, 1.28), gloss=k * 0.12); T.dusty(0.006, 0.5, grime=(0.060, 0.038, 0.020), color=(0.10, 0.072, 0.045))
    for T in legs: T.lay(T.xyz()[2].ramp(0.03, 0.22, 1.0, 0.0) * T.edge(0.005) * T.broken().ramp(0.40, 0.58) * 0.7, tint=(1.5, 1.42, 1.3), rough=0.6)
    for T in door:
        x, y, z = T.xyz(); T.lay(every(T, x, 0.503, 0.040, (0.03, 0.13)) * (z - 0.79).abs().ramp(0.03, 0.12, 1.0, 0.0) * T.broken(9.0, 48.0).ramp(0.25, 0.6) * 0.5, color=(0.018, 0.040, 0.030), rough=0.24)
        core(T, 0.0022, 0.6).lay(z.ramp(0.0, 0.20, 1.0, 0.0) * T.broken(4.0, 40.0).ramp(0.42, 0.66) * 0.18, color=(0.055, 0.062, 0.055), rough=0.7)
    for T in cold: T.yellow(0.35).lay(T.nook(0.012) * 0.30, color=(0.12, 0.115, 0.09), rough=0.8); chipped(T, (0.16, 0.16, 0.155), 0.003, 0.7, 0.60)
    for T in hot: T.lay(T.nook(0.014) * 0.30, color=(0.075, 0.066, 0.046), rough=0.7)                                                   # she wipes it every evening: only what a cloth cannot reach
    for T in frame: T.yellow(0.35).lay(T.nook(0.012) * 0.6, color=(0.13, 0.125, 0.10), rough=0.85)
    for T in top: core(T, 0.0025, 0.7)
    for T in knit:
        pill = T.noise(T.pos(), 260.0, 2, 0.6).ramp(0.66, 0.74) * T.noise(T.pos(), 9.0, 3).ramp(0.42, 0.62); T.lay(pill * 0.6, tint=(1.22, 1.22, 1.20), height=pill, depth=0.0012)
    M = Marks(); up = (0, 0, 1); on = ("table top lie",)
    M.put("ring", (-0.775, -0.615, 0.7445), (0.078, 0.078), up, on, (0.30, 0.205, 0.120), seed=5, much=0.60, thick=0.006)
    M.lay([T for q in (table, legs, door, cold, hot, frame, top, knit) for T in q])


def friend_room(cam=None):
    """A flat let for years and made warm: old gloss on the window, curtains paler where the sun finds them, a lamp touched at one height."""
    gloss, shelf, brass, cloth, wall = (worn(n) for n in ("window gloss", ("varnish lie", "varnish up"), "old brass", "ochre curtain", "clay emulsion"))
    for T in gloss:
        z = T.xyz()[2]; T.yellow(0.35).dusty(0.016, 0.6).knocked(0.005, 0.42, where=(z - 0.79).abs().ramp(0.03, 0.30, 1.0, 0.15))
        T.lay(T.ball((0.17, 1.66, 1.455), (0.16, 0.06, 0.07)) * T.broken(9.0, 48.0).ramp(0.28, 0.62) * 0.5, color=(0.16, 0.145, 0.11), rough=0.3)
    for T in shelf: T.lay(T.edge(0.005) * T.broken().ramp(0.42, 0.6) * 0.6, tint=(1.6, 1.5, 1.35), rough=0.55).lay(T.up().ramp(0.8, 0.95) * T.noise(T.pos(), 14.0, 3).ramp(0.35, 0.65) * 0.3, color=DUST, rough=0.85)
    for T in brass:
        z = T.xyz()[2]; hand = (z - 1.10).abs().ramp(0.05, 0.22, 1.0, 0.0); T.lay(T.broken(12.0, 70.0).ramp(0.34, 0.62) * (1.0 - hand) * 0.55, tint=(0.50, 0.46, 0.40), gloss=0.16).lay(hand * 0.5, tint=(1.25, 1.22, 1.12), gloss=-0.10)
    for T in cloth:
        x = T.xyz()[0]; k = (x + 0.50).abs().ramp(0.02, 0.11, 1.0, 0.0).max((x - 0.76).abs().ramp(0.02, 0.11, 1.0, 0.0)); T.lay(k * 0.45, tint=(1.30, 1.32, 1.42))
    for T in wall: T.lay(T.nook(0.05) * T.broken(4.0, 40.0).ramp(0.35, 0.65) * 0.35, tint=(0.62, 0.60, 0.58))
    M = Marks()
    for k, x in enumerate((-0.33, 0.13, 0.20, 0.72)): M.put("tide", (x, 1.63, 0.80), (0.13, 0.10), (0, 0, 1), ("window gloss",), (0.20, 0.185, 0.145), seed=5 + k, much=0.6)
    M.lay([T for q in (gloss, shelf, brass, cloth, wall) for T in q])


def plain_room(cam=None):
    """A guest room made ready: clean, but the furniture came second-hand and cases have stood against it."""
    board, edge, gloss, paper, pile, plug, rad = (worn(n) for n in ("laminate", "varnish", "gloss", "emulsion", "room carpet", "plastic", "metal"))
    for T in board: core(T, 0.0030, 0.9).lay(T.xyz()[2].ramp(0.0, 0.35, 1.0, 0.0) * T.broken(4.0, 40.0).ramp(0.44, 0.64) * 0.5, tint=(1.35, 1.32, 1.25), rough=0.65)
    for T in edge: T.lay(T.edge(0.005) * T.broken().ramp(0.42, 0.6) * 0.65, tint=(1.5, 1.42, 1.3), rough=0.55).dusty(0.01, 0.4)
    for T in gloss: T.yellow(0.35).dusty(0.016, 0.6).knocked(0.005, 0.52)
    for T in paper: T.dusty(0.04, 0.30, grime=(0.13, 0.125, 0.11))
    for T in pile: T.lay(T.nook(0.07) * T.broken(6.0, 90.0).ramp(0.34, 0.6) * 0.5, color=(0.12, 0.115, 0.105))
    for T in plug: T.yellow(0.5).dusty(0.006, 0.6)
    for T in rad: T.scratched(0.35)
    M = Marks()                                                        # the wall at the bed's head, the wall over the heater, and where a case stood
    M.put("scrape", (1.10, 0.0, 0.72), (0.70, 0.12), (0, 1, 0), ("emulsion",), (0.22, 0.215, 0.19), turn=3, seed=3).put("holes", (1.62, 0.0, 1.66), (0.12, 0.09), (0, 1, 0), ("emulsion",), (0.30, 0.29, 0.26), FILLER, deep=0.0010, seed=4)
    M.put("grime", (2.21, 0.0, 1.105), (0.24, 0.28), (0, 1, 0), ("emulsion",), (0.20, 0.19, 0.155), seed=5, much=0.7)
    M.put("dents", (2.05, 0.016, 0.055), (0.46, 0.08), (0, 1, 0), ("gloss",), (0.33, 0.25, 0.16), deep=0.002, seed=6)
    M.lay([T for q in (board, edge, gloss, paper, pile, plug, rad) for T in q])


def student_room(cam=None):
    """A room in a hall of residence: one student after another, the same chair, the same desk, the same patch of wall over the bed."""
    wall, skirt, desk, unit, cloth, wood, floor, bed, shell, plug, seat = (worn(n) for n in (("lit wall", "far wall", "near wall"), "skirting white", "desk top", "desk side", "chair cloth", "chair wood", "carpet", "bed steel", "laptop shell", "white plastic", "chair shell"))
    for T in wall: T.low(0.10, 0.30, 0.35, color=(0.18, 0.175, 0.16)).lay(T.nook(0.04) * 0.3, tint=(0.66, 0.65, 0.62))
    for T in skirt: T.yellow(0.35).dusty(0.016, 0.75).knocked(0.005, 0.62)
    for T in desk:
        core(T, 0.0028, 1.0); P = T.pos(); k = T.noise(T.warp(T.stretch(P, (0.05, 1.0, 1.0)), 0.01, 17), 420.0, 1, 0.5).ramp(0.67, 0.73); T.lay(k * T.noise(P, 5.0, 3).ramp(0.36, 0.6) * 0.5, tint=(1.35, 1.32, 1.26), gloss=k * 0.15)
        T.lay((T.xyz()[1] - 3.40).ramp(0.02, 0.16, 1.0, 0.0) * T.broken(6.0, 50.0).ramp(0.3, 0.65) * 0.45, tint=(0.80, 0.77, 0.72), gloss=-0.12)                    # forearms, at the front
    for T in unit: core(T, 0.0028, 0.9).lay(T.xyz()[2].ramp(0.04, 0.34, 1.0, 0.0) * T.broken(4.0, 40.0).ramp(0.42, 0.64) * 0.5, color=(0.10, 0.095, 0.085), rough=0.7)
    for T in cloth:
        P = T.pos(); n = T.noise(P, 9.0, 3).ramp(0.38, 0.62); sit = T.ball((1.60, 2.41, 0.43), (0.34, 0.34, 0.16)).max(T.ball((1.84, 2.20, 0.74), (0.26, 0.26, 0.26)))
        pill = T.noise(P, 230.0, 2, 0.6).ramp(0.66, 0.74) * n; T.lay(sit * n * 0.6, tint=(0.78, 0.76, 0.75), rough=0.55).lay(pill * 0.7, tint=(1.35, 1.34, 1.32), height=pill, depth=0.0014)
        T.lay(T.edge(0.012) * T.broken(7.0, 80.0).ramp(0.44, 0.60) * 0.6, tint=(1.6, 1.58, 1.52))                                                                # the piping is worn through to the pale thread
    for T in wood:
        T.lay(T.edge(0.006) * T.broken(6.0, 70.0).ramp(0.42, 0.58) * 0.75, tint=(1.75, 1.62, 1.42), rough=0.6); T.rubbed(T.up().ramp(0.4, 0.95) * (T.xyz()[2] - 0.57).abs().ramp(0.02, 0.06, 1.0, 0.0), color=(0.060, 0.036, 0.020), much=0.6, rough=0.22)
    for T in floor: T.lay(T.nook(0.07) * T.broken(6.0, 90.0).ramp(0.34, 0.6) * 0.65, color=(0.105, 0.100, 0.090))
    for T in bed: chipped(T, r=0.003, much=0.9)
    for T in shell: T.lay(T.ball((1.33, 3.50, 0.755), (0.07, 0.06, 0.03)).max(T.ball((1.54, 3.50, 0.755), (0.07, 0.06, 0.03))) * 0.6, gloss=-0.18, tint=(0.88, 0.87, 0.85)).scratched(0.3)
    for T in plug: T.yellow(0.5).dusty(0.006, 0.6)
    for T in seat: T.scratched(0.4, 500.0)
    M = Marks(); E = (-1, 0, 0); w = ("lit wall",)
    M.put("grime", (3.04, 1.16, 0.98), (0.52, 0.30), E, w, (0.24, 0.225, 0.18), seed=3, much=0.7)                                                               # heads, over the pillow
    for k, (y, z) in enumerate(((0.98, 1.36), (1.56, 1.37), (0.97, 1.82))): M.put("tape", (3.04, y, z), (0.052, 0.024), E, w, (0.33, 0.30, 0.22), WHITE_OLD, turn=(38, -41, -36)[k], seed=6 + k, much=0.9)
    M.put("holes", (3.04, 2.22, 1.56), (0.10, 0.08), E, w, (0.26, 0.25, 0.22), FILLER, deep=0.0010, seed=9).put("scrape", (3.04, 2.86, 0.74), (0.55, 0.12), E, w, (0.16, 0.155, 0.14), turn=2, seed=10)
    M.put("scuff", (3.04, 2.27, 0.24), (0.30, 0.14), E, w, SOLE, seed=11, much=0.8)
    M.put("ring", (1.765, 3.505, 0.74), (0.084, 0.084), (0, 0, 1), ("desk top",), (0.16, 0.115, 0.075), seed=12, much=0.75, thick=0.006)
    M.lay([T for q in (wall, skirt, desk, unit, cloth, wood, floor, bed, shell, plug, seat) for T in q])


def evidence_table(cam=None):
    """A made, graphic table: only a breath of use on the wood, far from the slips."""
    for T in worn("table oak"):
        k = T.noise(T.warp(T.stretch(T.pos(), (0.05, 1.0, 1.0)), 0.01, 17), 700.0, 1, 0.5).ramp(0.69, 0.75) * T.noise(T.pos(), 9.0, 3).ramp(0.45, 0.65); T.lay(k * 0.30, tint=(1.35, 1.32, 1.26), gloss=k * 0.12).done()


# her_kitchen is written but left out: most of its pictures were taken without wear, and a mark must not come and go between two shots
PLACES = {f.__name__: f for f in (drive_night, pavement, lockers, teaching_lab, hospital_bay, friend_room, plain_room, student_room, evidence_table)}
