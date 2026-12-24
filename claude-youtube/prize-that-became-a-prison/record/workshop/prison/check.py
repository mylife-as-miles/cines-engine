"""Build the prison exterior without rendering and print where things fall in each camera's frame.
Holds the machine's render lock while Blender runs, like shoot.py."""
import fcntl, math, os, sys, time
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, os.path.join(ROOT, "..", "noir-kit"))
sys.path.insert(0, os.path.join(ROOT, "scenes"))
sys.path.insert(0, os.path.join(ROOT, "scenes", "stages"))
lock = open("/tmp/cines_render.lock", "w")
t00 = time.time()
fcntl.flock(lock, fcntl.LOCK_EX)
t0 = time.time()
print("CHECK waited", round(t0 - t00), "s")
import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
sk.reset()
import prison_exterior as mod
import prison_exterior_set as st
mod.build(cast="--cast" in sys.argv)
print("BUILD s", round(time.time() - t0, 1))
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
tris = 0
dg = bpy.context.evaluated_depsgraph_get()
print("OBJECTS", len(bpy.data.objects), "MESHES", len(bpy.data.meshes))
o = bpy.data.objects["mast_pole_0"]
zs = sorted(((o.matrix_world @ v.co) for v in o.data.vertices), key=lambda p: p.z)
print("POLE bottom r", round(math.hypot(zs[0].x - st.MAST_X, zs[0].y - st.MAST_Y[0]), 3), "top r", round(math.hypot(zs[-1].x - st.MAST_X, zs[-1].y - st.MAST_Y[0]), 3), "z", round(zs[0].z, 2), round(zs[-1].z, 2))
h = st.OBJ["height"]
print("HEIGHT map", h.shape, "min", round(float(h.min()), 3), "mean", round(float(h.mean()), 3), "below 0.33:", round(float((h < 0.33).mean()) * 100, 2), "%")
x0, x1, y0, y1 = st.IMG_RECT
sub = h[:, int((st.ROAD_A - x0) * 8):int((st.ROAD_B - x0) * 8)]
print("  on the perimeter road below 0.33:", round(float((sub < 0.33).mean()) * 100, 1), "%")


def proj(cam, p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return f"({v.x:.3f}, {v.y:.3f}; {v.z:.0f} m)"


def lum(p, n, albedo):
    """Scene-linear radiance of a diffuse surface at p with normal n under the lamps (no shadows, no bounce)."""
    L = 0.0
    P = np.array([p], float)
    for li in st.LIGHTS:
        v = P - np.array(li["loc"])
        d2 = float((v * v).sum())
        e = li["power"] / (4 * math.pi * d2)
        if li["kind"] == "spot":
            ca = float(v @ np.array(li["dir"])) / math.sqrt(d2)
            ch = math.cos(li["half"])
            t = min(1.0, max(0.0, (ca - ch) / max(li["blend"] * (1 - ch), 1e-4)))
            e *= t * t * (3 - 2 * t)
        cosi = max(0.0, float(-(v @ np.array(n))[0]) / math.sqrt(d2)) if hasattr(v @ np.array(n), "__len__") else 0
        L += albedo * e * cosi / math.pi
    return L


tx, ty = st.TOWER
pts = {
    "wall": {
        "mast -28 head": (-10.7, -28.0, 8.85), "mast -28 foot": (-11, -28, 0.3), "mast +28 head": (-10.7, 28, 8.85),
        "mast 56 head": (-10.7, 56, 8.85), "mast 84 head": (-10.7, 84, 8.85),
        "gate lamp": (-3.6, 0, 8.4), "gate mast top": (1.2, 0, 9.65), "pier a top": (-0.3, -4.4, 6.2), "pier b top": (-0.3, 4.4, 6.2),
        "tower shaft near foot": (tx - 1.7, ty - 1.7, 0), "tower shaft far foot": (tx - 1.7, ty + 1.7, 0),
        "tower deck near": (tx - 2.8, ty - 2.8, 11.4), "tower deck far-left": (tx - 2.8, ty + 2.8, 11.4), "tower deck right": (tx + 2.8, ty - 2.8, 11.4),
        "tower roof near": (tx - 2.6, ty - 2.6, 14.2), "tower roof right": (tx + 2.6, ty - 2.6, 14.2), "tower aerial top": (tx + 2.0, ty + 1.9, 17.55),
        "tower flood s": (tx - 2.55, ty - 1.7, 11.26),
        "wall top y-45": (0, -45, 6.16), "wire top y-45": (0.27, -45, 7.0), "wall top y-40": (0, -40, 6.16), "wall top y-30": (0, -30, 6.16), "wall foot y-45": (0, -45, 0),
        "wall top y60": (0, 60, 6.16), "wall top y232": (0, 232, 6.16), "kerb y-48": (-1.75, -48, 0.12), "far kerb y-48": (-9.75, -48, 0.12),
        "block a near top": (10.5, 10, 16.7), "block a far top": (10.5, 52, 16.7), "block a end right top": (24.5, 10, 16.7),
        "block b near top": (10.5, 46, 23.2), "block b far top": (10.5, 140, 23.2), "block b end right": (24.5, 46, 23.2),
        "block b win w6f6": (10.5, 46 + 1.6 + 2.8 * 6, 20.2), "block b win w9f5": (10.5, 46 + 1.6 + 2.8 * 9, 17.1), "block b win w14f6": (10.5, 46 + 1.6 + 2.8 * 14, 20.2), "block b win w27f6": (10.5, 46 + 1.6 + 2.8 * 27, 20.2),
        "wire top y-10": (0.27, -10, 7.0), "wire top y30": (0.27, 30, 7.0), "wire top y66": (0.27, 66, 7.0), "wire top y100": (0.27, 100, 7.0),
        "puddle 1": (-6.0, -55, 0), "puddle 2": (-4.2, -49.5, 0), "puddle 3": (-8.3, -52, 0), "fence post": (-13.6, -50, 2.0), "mast -56 foot": (-11, -56, 0.3),
    },
    "gate": {
        "gate top left": (0.17, 3.2, 5.0), "gate top right": (0.17, -3.2, 5.0), "gate foot left": (0.17, 3.2, 0), "gate foot right": (0.17, -3.2, 0),
        "pier left out top": (-0.3, 4.4, 6.2), "pier right out top": (-0.3, -4.4, 6.2), "wire top centre": (0.27, 0, 7.0),
        "gate lamp": (-3.6, 0, 8.4), "gate lamp housing top": (-3.6, 0, 8.62), "gate mast top": (1.2, 0, 9.65), "arm tip": (-3.78, 0, 8.66),
        "block a near top": (10.5, 10, 16.7), "block a near at wire": (10.5, 10, 9.7), "block a end far top": (24.5, 10, 16.7),
        "block a win w0f3": (10.5, 11.6, 10.9), "block a win w1f4": (10.5, 14.4, 14.0), "block a win w0f4": (10.5, 11.6, 14.0), "block a win w2f3": (10.5, 17.2, 10.9),
        "block a win s1f4": (10.5 + 1.8 + 2.8, 10, 14.0), "block a win s0f3": (10.5 + 1.8, 10, 10.9),
        "call post top": (-12.0, 5.0, 1.44), "call post foot": (-12.0, 5.0, 0.1), "stop line": (-11.4, 0, 0), "manhole": (-6.4, -2.5, 0),
        "puddle approach": (-13.7, -1.0, 0), "puddle road": (-6.6, 1.0, 0), "bollard l": (-1.4, 3.87, 1.1), "bollard r": (-1.4, -3.87, 1.1),
        "cctv": (-0.72, -3.8, 5.26), "wall left edge y12": (0, 12, 6.16), "wall right edge y-12": (0, -12, 6.16),
        "tower near": (tx - 2.8, ty + 2.8, 11.4), "kerb fillet left": (-12.75, 4.5, 0.12), "far kerb left": (-9.75, 7.5, 0.12),
        "mast +28 head": (-10.7, 28, 8.85), "mast -28 head": (-10.7, -28, 8.85),
    },
    "tower": {
        "shaft foot near": (tx - 1.7, ty + 1.7, 0), "shaft foot left": (tx + 1.7, ty + 1.7, 0), "shaft foot right": (tx - 1.7, ty - 1.7, 0),
        "shaft top near": (tx - 1.7, ty + 1.7, 10.4),
        "deck near": (tx - 2.8, ty + 2.8, 11.4), "deck left": (tx + 2.8, ty + 2.8, 11.4), "deck right": (tx - 2.8, ty - 2.8, 11.4),
        "roof near": (tx - 2.6, ty + 2.6, 14.2), "roof left": (tx + 2.6, ty + 2.6, 14.2), "roof right": (tx - 2.6, ty - 2.6, 14.2),
        "aerial top": (tx + 2.0, ty + 1.9, 17.55), "searchlight": (tx - 1.85, ty, 14.7), "flood n": (tx - 2.55, ty + 1.7, 11.26),
        "wall top y-9": (0, -9, 6.16), "wire top y-9": (0.27, -9, 7.0), "wall top y-4": (0, -4.4, 6.2), "wire top y-14": (0.27, -14, 7.0), "wire top y-19": (0.27, -19, 7.0),
        "wall foot y-12": (0, -12, 0), "wall top y-40": (0, -40, 6.16), "wall top y-60": (0, -60, 6.16),
        "mast -28 head": (-10.7, -28, 8.85), "mast -28 foot": (-11, -28, 0.3), "mast -56 head": (-10.7, -56, 8.85),
        "gate lamp": (-3.6, 0, 8.4), "officer head": (tx - 1.25, ty + 0.35, 11.62 + 1.75),
    },
}
for n, c in mod.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    mod.apply_camera(n)
    bpy.context.view_layer.update()
    print(f"\n== {n}  (x right 0..1, y up 0..1)")
    for k, p in pts[n].items():
        print(f"  {k:26s} {proj(cam, p)}")
    r = mod._STATE["rain"][n]
    co = np.empty(len(r.data.vertices) * 3, np.float32)
    r.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)[::8]
    print("  rain streaks", len(co), "x", co[:, 0].min().round(1), co[:, 0].max().round(1), "y", co[:, 1].min().round(1), co[:, 1].max().round(1), "z", co[:, 2].min().round(1), co[:, 2].max().round(1))
    dd = np.linalg.norm(co - np.array(c["loc"]), axis=1)
    print("  rain distance from camera: median", round(float(np.median(dd)), 1), "p10", round(float(np.percentile(dd, 10)), 1), "p90", round(float(np.percentile(dd, 90)), 1))

print("\n== estimated scene-linear radiance (direct only), then x exposure")
samples = {
    "wall face y-28 z2 (pool centre)": ((0, -28, 2.0), (-1, 0, 0), 0.25),
    "wall face y-28 z5.5": ((0, -28, 5.5), (-1, 0, 0), 0.25),
    "wall face y-42 z2 (between pools)": ((0, -42, 2.0), (-1, 0, 0), 0.25),
    "wall face y-14 z2 (between)": ((0, -14, 2.0), (-1, 0, 0), 0.25),
    "road y-28 x-5": ((-5, -28, 0), (0, 0, 1), 0.04),
    "road y-55 x-6 (wall cam foreground)": ((-6, -55, 0), (0, 0, 1), 0.04),
    "tower outer face z5": ((tx - 1.7, ty, 5.0), (-1, 0, 0), 0.235),
    "tower outer face z9": ((tx - 1.7, ty, 9.0), (-1, 0, 0), 0.235),
    "tower n face z5": ((tx, ty + 1.7, 5.0), (0, 1, 0), 0.235),
    "tower n face z9": ((tx, ty + 1.7, 9.0), (0, 1, 0), 0.235),
    "tower s face z5": ((tx, ty - 1.7, 5.0), (0, -1, 0), 0.235),
    "cabin spandrel w": ((tx - 1.9, ty, 12.1), (-1, 0, 0), 0.17),
    "cabin spandrel n": ((tx, ty + 1.9, 12.1), (0, 1, 0), 0.17),
    "gate top centre": ((0.17, 0, 4.8), (-1, 0, 0), 0.165),
    "gate mid centre": ((0.17, 0, 2.5), (-1, 0, 0), 0.165),
    "gate foot centre": ((0.17, 0, 0.4), (-1, 0, 0), 0.165),
    "gate mid left edge": ((0.17, 3.0, 2.5), (-1, 0, 0), 0.165),
    "gate top left corner": ((0.17, 3.0, 4.8), (-1, 0, 0), 0.165),
    "lintel": ((-0.1, 0, 5.5), (-1, 0, 0), 0.185),
    "pier z3": ((-0.3, 3.8, 3.0), (-1, 0, 0), 0.185),
    "threshold": ((-1.0, 0, 0), (0, 0, 1), 0.19),
    "road in front of gate x-6": ((-6, 0, 0), (0, 0, 1), 0.04),
    "wall y8 z3 (gate frame left)": ((0, 8, 3.0), (-1, 0, 0), 0.25),
    "wall y-8 z3": ((0, -8, 3.0), (-1, 0, 0), 0.25),
    "wall y-14 top z5.8 (tower cam)": ((0, -14, 5.8), (-1, 0, 0), 0.25),
    "block a facade z14 y12": ((10.5, 12, 14.0), (-1, 0, 0), 0.105),
    "block a end face z14": ((14, 10, 14.0), (0, -1, 0), 0.105),
}
for k, (p, nrm, alb) in samples.items():
    L = 0.0
    for li in st.LIGHTS:
        v = np.array(p, float) - np.array(li["loc"])
        d2 = float(v @ v)
        e = li["power"] / (4 * math.pi * d2)
        if li["kind"] == "spot":
            ca = float(v @ np.array(li["dir"])) / math.sqrt(d2)
            ch = math.cos(li["half"])
            t = min(1.0, max(0.0, (ca - ch) / max(li["blend"] * (1 - ch), 1e-4)))
            e *= t * t * (3 - 2 * t)
        cosi = max(0.0, -float(v @ np.array(nrm, float)) / math.sqrt(d2))
        L += alb * e * cosi / math.pi
    print(f"  {k:38s} L {L:7.3f}   at -1.5 EV {L * 2 ** -1.5:6.3f}")
if "--save" in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(__file__), "prison.blend"))
print("CHECK total", round(time.time() - t0, 1), "s")
