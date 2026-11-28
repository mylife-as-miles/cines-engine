"""Shared parts of the real-camera-move shots (M1-M8): one continuous Cycles camera move per shot over a stage of the
film, saved as a self-contained .blend that scenes/anim_tests/render.py (or render_queue.py here) renders on a box
with only Blender 5.3.

A shot is built in two steps, so the move can be tuned without rebuilding the stage:
  1. stage: reset, build the stage exactly as scenes/shoot.py does (the stage modules are Codex's: imported, never
     edited), put a camera "anim_cam" where the plate camera stands and apply the stage's own per-camera hook
     (light trims, cast and island visibility, glass, haze, lens shift, clipping, denoiser), delete everything that
     hook hides, add the shot's own dressing (dust, haze, rain, a prop), and save a cache .blend;
  2. move: open the cache, bake the camera move (one key per frame, location and rotation, focal length and focus
     distance), set the film's final render settings and save the shot .blend.

Clock: the body of the shot (its length in seconds at 24 fps) plus a 10-frame handle at each end; the file runs
frames 1..N and the cut uses 11..N-10. The move runs at constant speed through the whole body (it eases in and out
inside the handles only), so the edit can take any sub-range without seeing an acceleration.
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.dirname(HERE)
PROD = os.path.dirname(SCENES)
NOIR = os.path.normpath(os.path.join(PROD, "..", "noir-kit"))
ANIM_TESTS = os.path.join(SCENES, "anim_tests")
for _p in (NOIR, SCENES, os.path.join(SCENES, "stages"), ANIM_TESTS, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import common as C  # noqa: E402  (scenes/anim_tests/common.py: keys, dust, haze pockets, settings, save)

FPS = 24
HANDLE = 10
OUT = os.path.join(PROD, "out", "anim_moves")
CACHE = os.path.join(OUT, "cache")
BLENDS = os.path.join(OUT, "blend")


class Clock:
    """Frames of one shot: body seconds plus a 10-frame handle each end."""

    def __init__(self, seconds):
        self.body = int(round(seconds * FPS))
        self.f0 = 1
        self.f1 = self.f0 + self.body + 2 * HANDLE - 1
        self.cut0, self.cut1 = self.f0 + HANDLE, self.f0 + HANDLE + self.body - 1
        self.frames = list(range(self.f0, self.f1 + 1))
        self.n = len(self.frames)

    def u(self, f):
        """0..1 progress along the file (frame f0 = 0, f1 = 1)."""
        return (f - self.f0) / (self.n - 1)

    def progress(self, f):
        """The move's 0..1 position at frame f: eased only inside the handles, constant speed through the body."""
        return C.cruise(self.u(f), ease=HANDLE / (self.n - 1))

    def t(self, f):
        return (f - self.f0) / FPS


def log(msg):
    print(f"MOVES {msg}", flush=True)


# ------------------------------------------------------------------ stage step

def build_stage(stage, cam_name, cast=False, env=None):
    """Build a stage, place 'anim_cam' at the plate camera and run the stage's per-camera hook. Returns (module,
    camera spec)."""
    for k, v in (env or {}).items():
        os.environ[k] = v
    import importlib
    import setkit as sk
    sk.reset()
    t0 = time.time()
    mod = importlib.import_module(stage)
    mod.build(cast=cast)
    log(f"stage {stage} built in {time.time() - t0:.0f} s (cast {cast})")
    spec = dict(mod.CAMERAS[cam_name])
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o, do_unlink=True)
    focus = spec.get("focus")
    focus = focus if focus and focus in bpy.data.objects else None
    cam = sk.camera(spec["loc"], spec["aim"], lens=spec.get("lens", 35), focus=focus, fstop=spec.get("fstop", 4.0))
    cam.name = cam.data.name = "anim_cam"
    cam["stage_camera"] = cam_name
    cam["aim_target"] = cam.constraints[0].target.name if cam.constraints else ""
    if hasattr(mod, "apply_camera"):
        mod.apply_camera(cam_name)
    return mod, spec


def prune_hidden(keep=()):
    """Delete what the stage's per-camera hook hid (other islands, the cast in an empty frame, other cameras' rain),
    unless something still in the picture uses it (a rig, a parent, a modifier or constraint target)."""
    hidden = {o for o in bpy.data.objects if o.hide_render and o.type != "CAMERA" and o.name not in keep}
    users = bpy.data.user_map(subset=hidden)
    removable = set(hidden)
    changed = True
    while changed:
        changed = False
        for o in list(removable):
            for u in users.get(o, ()):
                if isinstance(u, bpy.types.Object) and u not in removable and u is not o:
                    removable.discard(o)
                    changed = True
                    break
            else:
                if any(ch not in removable for ch in o.children):
                    removable.discard(o)
                    changed = True
    n = len(removable)
    for o in removable:
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.node_groups, bpy.data.images,
                 bpy.data.armatures, bpy.data.curves):
        for d in [d for d in coll if d.users == 0]:
            coll.remove(d)
    log(f"pruned {n} hidden objects (kept {len(hidden) - n} hidden ones still in use); {len(bpy.data.objects)} left")
    return n


def remove_dark_lights():
    """Lights trimmed to nothing for this camera cost the light tree but add no light: delete them."""
    gone = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.energy <= 0.0]
    for o in gone:
        bpy.data.objects.remove(o, do_unlink=True)
    log(f"removed {len(gone)} lights trimmed to 0 W")


def stage_settings(mod, spec, world=None, noise_threshold=None):
    """Record what the stage's render path sets beside its camera hook, for the move step to apply."""
    sc = bpy.context.scene
    sc["move_exposure"] = float(spec.get("exposure", getattr(mod, "EXPOSURE", -2.0)))
    sc["move_world"] = float(world if world is not None else getattr(mod, "WORLD", 0.0))
    nt = noise_threshold if noise_threshold is not None else spec.get("noise_threshold",
                                                                      getattr(mod, "NOISE_THRESHOLD", 0.03))
    sc["move_noise_threshold"] = float(nt)
    keep = {}
    for k in ("sample_clamp_indirect", "blur_glossy", "volume_step_rate", "denoising_prefilter", "denoising_quality",
              "denoising_input_passes", "caustics_reflective", "caustics_refractive", "transparent_max_bounces",
              "adaptive_min_samples"):
        if hasattr(sc.cycles, k):
            keep[k] = getattr(sc.cycles, k)
    sc["move_cycles"] = {k: (v if not isinstance(v, bool) else int(v)) for k, v in keep.items()}


def save_cache(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    log(f"cache saved {path} ({os.path.getsize(path) / 1e6:.1f} MB)")


def open_cache(path):
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False, use_scripts=False)
    return bpy.context.scene


# ------------------------------------------------------------------ move step

def animate_camera(clock, locs, aims, lens, fstop, focus, rolls=None):
    """Bake the move onto 'anim_cam' (its shift and clipping as the stage hook left them). `lens` and `focus` are
    numbers or per-frame lists; `focus` None turns depth of field off."""
    cam = bpy.data.objects["anim_cam"]
    for c in list(cam.constraints):
        cam.constraints.remove(c)
    aim = bpy.data.objects.get(cam.get("aim_target", "")) if cam.get("aim_target") else None
    if aim is not None and aim.type == "EMPTY" and not aim.children:
        bpy.data.objects.remove(aim, do_unlink=True)
    frames = clock.frames
    rolls = rolls or [0.0] * len(frames)
    C.bake_object(cam, frames, [C.aim_matrix(l, a, r) for l, a, r in zip(locs, aims, rolls)])
    d = cam.data
    d.sensor_width, d.sensor_fit = 36.0, "HORIZONTAL"
    if isinstance(lens, (list, tuple)):
        C.bake(d, "lens", frames, lens)
    else:
        d.lens = lens
    if focus is None:
        d.dof.use_dof = False
    else:
        d.dof.use_dof = True
        d.dof.focus_object = None
        d.dof.aperture_fstop = fstop
        d.dof.aperture_blades = 7
        d.dof.aperture_rotation = math.radians(12)
        if isinstance(focus, (list, tuple)):
            C.bake(d, "dof.focus_distance", frames, focus)
        else:
            d.dof.focus_distance = focus
    bpy.context.scene.camera = cam
    return cam


def focus_on(locs, point):
    """Per-frame focus distance to a fixed world point along the view direction of each position."""
    p = Vector(point)
    return [(p - Vector(l)).length for l in locs]


def final_settings(clock, samples=128):
    """The film's final animation settings (common.film_settings) with this shot's frame range and the stage's own
    exposure, world, adaptive threshold and Cycles trims recorded by the stage step."""
    sc = bpy.context.scene
    exposure = sc.get("move_exposure", -1.5)
    world = sc.get("move_world", 0.0)
    nt = sc.get("move_noise_threshold", 0.03)
    trims = dict(sc.get("move_cycles", {}))
    C.film_settings(exposure=exposure, samples=samples, noise_threshold=nt)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = world
    for k, v in trims.items():
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError, ValueError):
            pass
    sc.frame_start, sc.frame_end = clock.f0, clock.f1
    sc["cut_frames"] = [clock.cut0, clock.cut1]
    C.volumes_off_blur()
    log(f"settings: {samples} spp, adaptive {nt}, exposure {exposure}, world {world}, frames {clock.f0}-{clock.f1} "
        f"(cut {clock.cut0}-{clock.cut1}), trims {trims}")


# ------------------------------------------------------------------ the speed the film measures

def _homography(a, b):
    """DLT homography from point sets a -> b (N x 2), normalised."""
    def norm(p):
        c = p.mean(0)
        s = math.sqrt(2) / max(1e-9, np.sqrt(((p - c) ** 2).sum(1)).mean())
        T = np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1]])
        return T, (np.c_[p, np.ones(len(p))] @ T.T)
    Ta, pa = norm(a)
    Tb, pb = norm(b)
    rows = []
    for (x, y, _), (u, v, _) in zip(pa, pb):
        rows.append([-x, -y, -1, 0, 0, 0, u * x, u * y, u])
        rows.append([0, 0, 0, -x, -y, -1, v * x, v * y, v])
    _, _, vt = np.linalg.svd(np.array(rows))
    H = vt[-1].reshape(3, 3)
    H = np.linalg.inv(Tb) @ H @ Ta
    return H / H[2, 2]


def predict_speed(clock, cam, points=None, near=0.05, keep=None, W=320, label=""):
    """What tools' shot_motion.py should measure on the render: the median over 0.25 s steps of the median frame-corner
    displacement under a homography fitted to scene points, in % of the frame width per second. The points are the
    first surfaces hit by a 24 x 14 grid of rays from the camera at the middle of the body (`keep(p)` filters them,
    e.g. to the lit island in a void), or `points` given."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    H = round(W * 9 / 16)
    if points is None:
        mid = (clock.cut0 + clock.cut1) // 2
        sc.frame_set(mid)
        dg = bpy.context.evaluated_depsgraph_get()
        mw = cam.matrix_world
        d = cam.data
        pts = []
        for j in range(14):
            for i in range(24):
                x = (i + 0.5) / 24 - 0.5
                y = ((j + 0.5) / 14 - 0.5) * 9 / 16
                v = Vector((x * 36.0 / d.lens + d.shift_x * 36.0 / d.lens,
                            y * 36.0 / d.lens + d.shift_y * 36.0 / d.lens, -1.0))
                dirw = (mw.to_3x3() @ v).normalized()
                origin = mw.translation + dirw * near
                for _ in range(8):           # through volume boxes (haze, mist): they are not surfaces
                    hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, origin, dirw)
                    if not hit or not C.is_volume_only(ob.original if hasattr(ob, "original") else ob):
                        break
                    origin = loc + dirw * 1e-3
                if hit and (keep is None or keep(loc)):
                    pts.append(loc.copy())
        points = pts
    lag = 6
    disp = []
    step = 3
    for f in range(clock.cut0, clock.cut1 - lag + 1, step):
        sc.frame_set(f)
        a = np.array([tuple(world_to_camera_view(sc, cam, p))[:2] for p in points])
        sc.frame_set(f + lag)
        b = np.array([tuple(world_to_camera_view(sc, cam, p))[:2] for p in points])
        a[:, 0] *= W
        b[:, 0] *= W
        a[:, 1] = (1 - a[:, 1]) * H
        b[:, 1] = (1 - b[:, 1]) * H
        Hm = _homography(a, b)
        corners = np.array([[0, 0, 1], [W, 0, 1], [W, H, 1], [0, H, 1]], float)
        pc = corners @ Hm.T
        pc = pc[:, :2] / pc[:, 2:]
        disp.append(float(np.median(np.linalg.norm(pc - corners[:, :2], axis=1))))
    sc.frame_set(clock.f0)
    px = float(np.median(disp))
    pct = px / W * 100 * 4
    log(f"predicted speed {label}: {pct:.2f} %/s of frame width ({px:.2f} px per 0.25 s at {W} px; "
        f"{len(points)} points; range {min(disp) / W * 400:.2f}-{max(disp) / W * 400:.2f})")
    return pct


def describe_path(clock, locs, aims, lens):
    a, b = Vector(locs[0]), Vector(locs[-1])
    c0, c1 = clock.cut0 - 1, clock.cut1 - 1
    body = (Vector(locs[c1]) - Vector(locs[c0])).length
    log(f"camera path: {tuple(round(v, 3) for v in a)} -> {tuple(round(v, 3) for v in b)}; body travel "
        f"{body:.3f} m in {clock.body / FPS:.2f} s ({body / (clock.body / FPS):.3f} m/s); aim "
        f"{tuple(round(v, 3) for v in aims[0])} -> {tuple(round(v, 3) for v in aims[-1])}; lens "
        f"{lens if not isinstance(lens, list) else (round(lens[0], 1), round(lens[-1], 1))}")


def lerp(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))
