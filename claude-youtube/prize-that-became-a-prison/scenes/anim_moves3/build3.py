"""Build one stage camera's plate shots as real camera moves: blend/<stage>/<camera>.blend, one moving camera per
shot (cam_<id>), textures in the package's shared tex/ folder (relative paths), plus a JSON record of each move.

    flock /tmp/cines_render.lock <bpy python> -I scenes/anim_moves3/build3.py -- <stage> <camera> [--only 00-02,..]

How the scene is taken from the stage (scenes/stages/<stage>.py is imported and never edited):
  1. build the stage with its cast, exactly as scenes/shoot.py does, and put the plate camera where shoot.py puts it;
  2. call setkit.render as shoot.py does (1920x1080, 128 samples, the camera's exposure and noise threshold), so the
     stage's own render hook runs in full: its per-camera trims, hidden objects, cheats, glass, haze, lens shift and
     Cycles settings, and any render_pre handler. bpy.ops.render.render is intercepted: at that moment, with the
     scene exactly as the plate was rendered, everything below runs and the file is saved; nothing is rendered;
  3. delete what the hook hid, and the lights it trimmed to nothing;
  4. for each shot: a camera with the plate's optics, the edit's crop turned into a longer lens and a lens shift
     (the crop's framing exactly, at the plate's perspective), its f-number raised with the lens so the depth of
     field reads as the crop did, and its move (plan.py) scaled to the shot's target speed, capped, and shrunk until
     no frame of the file shows more void, back faces or set edge than the plate's own framing does;
  5. the film's animation settings (motion blur 180 degrees, 24 fps, persistent data, animated seed, 1920x1080, PNG)
     over the stage's own exposure, AgX look, world, adaptive threshold and Cycles trims;
  6. every image written once into the shared tex/ folder (named by its content hash) and referenced relatively.
"""
import hashlib
import importlib
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.dirname(HERE)
PROD = os.path.dirname(SCENES)
NOIR = os.path.normpath(os.path.join(PROD, "..", "noir-kit"))
for _p in (NOIR, SCENES, os.path.join(SCENES, "stages"), os.path.join(SCENES, "anim_tests"),
           os.path.join(SCENES, "anim_moves"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import plan as PL  # noqa: E402

PKG = os.path.join(PL.OUT, "pkg")
TEX = os.path.join(PKG, "tex")
RECORDS = os.path.join(PL.OUT, "moves")
SENSOR = 36.0
ASPECT = 9.0 / 16.0
# the stages' own switches for building some cameras only (each says the build is otherwise the same)
FILTER_ENV = {"void_stage": "VOID_CAMS", "visiting_room": "VISIT_ONLY", "home": "HOME_ONLY",
              "hongkong_street": "HK_CAMS", "train": "TRAIN_CAMS", "hearing_room": "HEARING_CAMS"}
# how much more of the frame may be void (rays that hit nothing) at a move's extremes than in the plate's framing:
# rooms none; open sets some sky; the void stage is a void by design
MISS_TOL = {"void_stage": None, "prison_exterior": 0.04, "hongkong_street": None, "departure_gate": 0.02,
            "chicago_night": 0.02, "hotel_room": 0.015, "aircraft_cabin": 0.01}
MISS_TOL_DEFAULT = 0.004
BACK_TOL = 0.006          # more of the frame seeing back faces (the unfinished side of a flat or a prop)
NEAR = 0.10               # a ray hitting a surface this close to the lens: the camera is inside or against something
FAR_KEEP = 300.0          # speed points beyond this are the sky dome / distant city: not counted


def log(msg):
    print(f"M3 {msg}", flush=True)


DONE = {"saved": False}


class CaptureDone(BaseException):
    """Raised from the intercepted render operator once the scene is saved (BaseException: no stage hook's
    `except Exception` swallows it; their `finally` blocks run after the file is written)."""


# ---------------------------------------------------------------------------------------------- timing / progress

class Clock:
    def __init__(self, shot):
        self.n = shot["last"]
        self.frames = list(range(1, self.n + 1))

    def progress(self, f):
        import common as C
        return C.cruise((f - 1) / (self.n - 1), ease=PL.HANDLE / (self.n - 1))


# ---------------------------------------------------------------------------------------------- optics

def crop_optics(cam, shot):
    """Lens, shift and f-number that frame what the edit's crop (zoom z, centre c) framed, at the plate's position."""
    d = cam.data
    z = shot["zoom_mid"] * shot["lens_k"]
    cx, cy = shot["centre_mid"]
    sx0, sy0 = d.shift_x, d.shift_y
    lens = d.lens * z
    sx = z * (sx0 + (cx - 0.5))
    sy = z * (sy0 + (0.5 - cy) * ASPECT)
    fstop = d.dof.aperture_fstop * z
    return lens, sx, sy, fstop


def ray_dirs(M, lens, sx, sy, nx, ny, margin=0.0):
    """World directions of an nx x ny grid of rays through the frame (cell centres)."""
    R = M.to_3x3()
    out = []
    for j in range(ny):
        for i in range(nx):
            x = ((i + 0.5) / nx - 0.5) * (1 + margin) + sx
            y = (((j + 0.5) / ny - 0.5) * (1 + margin)) * ASPECT + sy
            v = Vector((x * SENSOR / lens, y * SENSOR / lens, -1.0))
            out.append((R @ v).normalized())
    return out


def centre_dir(M, lens, sx, sy):
    R = M.to_3x3()
    return (R @ Vector((sx * SENSOR / lens, sy * SENSOR / lens, -1.0))).normalized()


# ---------------------------------------------------------------------------------------------- ray casting

_SKIP = {}


def skip_obj(ob):
    """Things a camera ray passes: volume-only boxes (haze), objects hidden from the camera."""
    o = ob.original if hasattr(ob, "original") else ob
    k = o.name
    if k not in _SKIP:
        import common as C
        _SKIP[k] = (not o.visible_camera) or C.is_volume_only(o)
    return _SKIP[k]


def cast(sc, dg, origin, d, far=1e5):
    """First camera-visible surface along a ray: (hit, loc, normal, dist)."""
    o = origin.copy()
    travelled = 0.0
    for _ in range(12):
        hit, loc, nrm, _i, ob, _m = sc.ray_cast(dg, o, d, distance=far)
        if not hit:
            return False, None, None, None
        dist = travelled + (loc - o).length
        if not skip_obj(ob):
            return True, loc, nrm, dist
        travelled = dist + 1e-3
        o = loc + d * 1e-3
    return False, None, None, None


def view_stats(sc, dg, M, lens, sx, sy, nx=40, ny=22):
    """Fractions of the frame that see nothing (void), see a back face, or hit something against the lens; with the
    same three fractions for the outer band of the frame (where a set's edge first shows)."""
    C = M.translation
    n = miss = back = near = 0
    emiss = eback = en = 0
    for idx, d in enumerate(ray_dirs(M, lens, sx, sy, nx, ny)):
        i, j = idx % nx, idx // nx
        edge = i < 4 or i >= nx - 4 or j < 3 or j >= ny - 3
        hit, loc, nrm, dist = cast(sc, dg, C, d)
        n += 1
        en += edge
        if not hit:
            miss += 1
            emiss += edge
            continue
        if nrm.dot(d) > 0.05:
            back += 1
            eback += edge
        if dist < NEAR:
            near += 1
    return dict(miss=miss / n, back=back / n, near=near / n, emiss=emiss / max(1, en), eback=eback / max(1, en))


def speed_points(sc, dg, M, lens, sx, sy, keep_r=None, pivot=None):
    pts = []
    for d in ray_dirs(M, lens, sx, sy, 24, 14):
        hit, loc, _n, dist = cast(sc, dg, M.translation, d)
        if not hit or dist > FAR_KEEP:
            continue
        if keep_r is not None and pivot is not None and (loc - pivot).xy.length > keep_r:
            continue
        pts.append(np.array(loc))
    return np.array(pts)


# ---------------------------------------------------------------------------------------------- the rig

def T(v):
    return Matrix.Translation(v)


def rig(M0, P, move, k):
    """The camera matrix at move position k (each component times k) about pivot P."""
    M = M0.copy()
    C = M.translation.copy()
    d = move.get("dolly", 0.0) * k
    if d:
        M.translation = C + (P - C) * d
    right = M.to_3x3() @ Vector((1.0, 0.0, 0.0))
    right.z = 0.0
    if right.length < 1e-6:            # looking straight down: 'right' is the camera's own x
        right = M.to_3x3() @ Vector((1.0, 0.0, 0.0))
    right.normalize()
    p = move.get("pitch", 0.0) * k
    if p:
        M = T(P) @ Matrix.Rotation(-math.radians(p), 4, right) @ T(-P) @ M
    y = move.get("yaw", 0.0) * k
    if y:
        M = T(P) @ Matrix.Rotation(math.radians(y), 4, "Z") @ T(-P) @ M
    t, h = move.get("truck", 0.0) * k, move.get("ped", 0.0) * k
    if t or h:
        M.translation = M.translation + right * t + Vector((0.0, 0.0, h))
    tl = move.get("tilt", 0.0) * k
    if tl:                             # the camera turning about its own horizontal axis (+ = looking further down)
        C1 = M.translation.copy()
        M = T(C1) @ Matrix.Rotation(-math.radians(tl), 4, right) @ T(-C1) @ M
    return M


def ks(shot, clock):
    off = {"centre": 0.5, "start": 0.0, "end": 1.0}[shot["anchor"]]
    return [clock.progress(f) - off for f in clock.frames]


def project(pts, M, lens, sx, sy, W=320.0):
    """Pixel coordinates (W wide, y down) of world points; NaN behind the camera."""
    Mi = np.array(M.inverted())
    q = pts @ Mi[:3, :3].T + Mi[:3, 3]
    zc = -q[:, 2]
    with np.errstate(divide="ignore", invalid="ignore"):
        x = q[:, 0] / zc * lens / SENSOR - sx
        y = q[:, 1] / zc * lens / SENSOR - sy
    x = np.where(zc > 0.05, x, np.nan)
    return np.c_[(x + 0.5) * W, (ASPECT * 0.5 - y) * W]


def predict_speed(pts, mats, lens, sx, sy, cut, W=320.0):
    """The film's measure (moves.predict_speed): the median over 0.25 s steps of the median frame-corner displacement
    under a homography fitted to the scene points, in % of the frame width per second."""
    import moves as MV
    H = W * ASPECT
    lag, step = 6, 3
    disp = []
    for f in range(cut[0], cut[1] - lag + 1, step):
        a = project(pts, mats[f - 1], lens, sx, sy, W)
        b = project(pts, mats[f - 1 + lag], lens, sx, sy, W)
        ok = np.isfinite(a).all(1) & np.isfinite(b).all(1)
        if ok.sum() < 8:
            continue
        Hm = MV._homography(a[ok], b[ok])
        corners = np.array([[0, 0, 1], [W, 0, 1], [W, H, 1], [0, H, 1]], float)
        pc = corners @ Hm.T
        pc = pc[:, :2] / pc[:, 2:]
        disp.append(float(np.median(np.linalg.norm(pc - corners[:, :2], axis=1))))
    if not disp:
        return 0.0
    return float(np.median(disp)) / W * 100 * 4


# ---------------------------------------------------------------------------------------------- solving a move

def scaled(shape, s):
    return {k: v * s for k, v in shape.items()}


def solve(sc, dg, shot, M0, cam, stage, focus_pt):
    """Pivot, optics and the scaled, capped, edge-checked move of one shot. Returns a record dict."""
    lens, sx, sy, fstop = crop_optics(cam, shot)
    clock = Clock(shot)
    kk = ks(shot, clock)
    # the pivot: the focus object if the crop frames it, else the first surface at the crop's centre
    cdir = centre_dir(M0, lens, sx, sy)
    C0 = M0.translation.copy()
    hit, loc, _n, dist = cast(sc, dg, C0, cdir)
    piv_how = "ray"
    if isinstance(shot["pivot"], (list, tuple)):
        P = Vector(shot["pivot"])
        piv_how = "given"
    else:
        P = None
        if shot["pivot"] == "focus" and focus_pt is not None:
            q = M0.inverted() @ focus_pt
            if q.z < -0.05:
                x = q.x / -q.z * lens / SENSOR - sx
                y = q.y / -q.z * lens / SENSOR - sy
                if abs(x) < 0.40 and abs(y) < 0.40 * ASPECT:      # the focus is in the cropped frame: orbit round it
                    P = focus_pt.copy()
                    piv_how = "focus"
        if P is None:
            depth = dist if hit else 6.0
            depth = min(depth, 40.0)
            P = C0 + cdir * depth
    # speed points (for the void stage: the lit island round the pivot only)
    keep_r = 3.0 if stage == "void_stage" else None
    pts = speed_points(sc, dg, M0, lens, sx, sy, keep_r=keep_r, pivot=P)
    shape = shot["shape"]
    if shot.get("scale"):
        s = float(shot["scale"])
        unit = None
    else:
        mats1 = [rig(M0, P, shape, k) for k in kk]
        unit = predict_speed(pts, mats1, lens, sx, sy, shot["cut"]) if len(pts) >= 8 else 0.0
        s = shot["target"] / unit if unit > 1e-4 else 1.0
    s_speed = s
    capped = []
    for c, v in shape.items():
        lim = shot["limits"].get(c)
        if lim and abs(v * s) > lim:
            s = lim / abs(v)
            capped.append(c)
    # the dolly must never reach the pivot (or pass a near subject): at most 60 % of the way at the move's end
    if shape.get("dolly"):
        kmax = max(abs(k) for k in kk)
        dmax = abs(shape["dolly"]) * s * kmax
        if dmax > 0.6:
            s *= 0.6 / dmax
            capped.append("dolly-reach")
    # edge check: the plate's own framing is the reference; the extremes of the file (handles included) and its
    # quarter points must not show more void, back faces or near hits
    base_k = 0.0                       # the plate's framing: k = 0 for every anchor
    base = view_stats(sc, dg, rig(M0, P, scaled(shape, s), base_k), lens, sx, sy)
    tol_miss = shot.get("edge_tol") if shot.get("edge_tol") is not None else MISS_TOL.get(stage, MISS_TOL_DEFAULT)
    probe_ks = sorted({kk[0], kk[len(kk) // 4], kk[3 * len(kk) // 4], kk[-1]})
    shrinks = 0
    worst = None
    s_ok = s
    while True:
        mv = scaled(shape, s)
        bad = []
        worst = None
        for k in probe_ks:
            st = view_stats(sc, dg, rig(M0, P, mv, k), lens, sx, sy)
            dm = st["miss"] - base["miss"]
            de = st["emiss"] - base["emiss"]
            db = st["back"] - base["back"]
            dn = st["near"] - base["near"]
            if tol_miss is not None and (dm > tol_miss or de > tol_miss * 3):
                bad.append(f"void +{dm:.3f} (edge +{de:.3f}) at k {k:+.2f}")
            if db > (shot.get("back_tol") or BACK_TOL):
                bad.append(f"back faces +{db:.3f} at k {k:+.2f}")
            if dn > 0.0:
                bad.append(f"near +{dn:.3f} at k {k:+.2f}")
            worst = st if worst is None else {x: max(worst[x], st[x]) for x in st}
        if not bad or shot.get("skip_edge"):
            if bad:
                log(f"{shot['id']}: edge check notes (not applied: judged on the check frames) {'; '.join(bad[:3])}")
            s_ok = s
            break
        if shrinks >= 7:
            s_ok = 0.0
            break
        log(f"{shot['id']}: shrink x0.7 ({'; '.join(bad[:3])})")
        s *= 0.7
        shrinks += 1
    s = s_ok
    fallback = None
    if s == 0.0:
        # no arc the set supports: a plain push toward the pivot (the camera moves only into what it already sees)
        fallback = "push"
        shape = {"dolly": 0.06}
        s = 1.0
        if shot["anchor"] == "centre":
            shot["anchor"] = "start"
            kk = ks(shot, clock)
    mv = scaled(shape, s)
    mats = [rig(M0, P, mv, k) for k in kk]
    speed = predict_speed(pts, mats, lens, sx, sy, shot["cut"]) if len(pts) >= 8 else 0.0
    travel = (mats[-1].translation - mats[0].translation).length
    body_travel = (mats[shot["cut"][1] - 1].translation - mats[shot["cut"][0] - 1].translation).length
    rec = dict(id=shot["id"], stage=stage, camera=shot["camera"], frames=[1, clock.n], cut=shot["cut"],
               body=shot["body"], anchor=shot["anchor"], pivot=[round(v, 3) for v in P], pivot_how=piv_how,
               pivot_dist=round((P - C0).length, 3), lens=round(lens, 2), shift=[round(sx, 4), round(sy, 4)],
               fstop=round(fstop, 2), zoom_mid=round(shot["zoom_mid"], 3), move={k: round(v, 4) for k, v in mv.items()},
               target=shot["target"], unit_speed=round(unit, 3) if unit else unit, scale_for_speed=round(s_speed, 3),
               scale=round(s, 3), capped=capped, shrinks=shrinks, fallback=fallback, speed=round(speed, 2),
               travel_m=round(travel, 3), body_travel_m=round(body_travel, 3), base=base, worst=worst,
               edl_move=shot["edl_move"], edl_speed=shot["edl_speed"], why=shot.get("why", ""),
               safe=shot.get("safe", False), chapter=shot["is_chapter"], n_points=int(len(pts)))
    return rec, mats, (lens, sx, sy, fstop)


def make_camera(shot_id, src_cam, mats, optics, frames):
    import common as C
    lens, sx, sy, fstop = optics
    data = src_cam.data.copy()
    data.name = f"cam_{shot_id}"
    data.lens = lens
    data.shift_x, data.shift_y = sx, sy
    data.sensor_width, data.sensor_fit = SENSOR, "HORIZONTAL"
    if data.dof.use_dof:
        data.dof.aperture_fstop = fstop
    ob = bpy.data.objects.new(f"cam_{shot_id}", data)
    bpy.context.scene.collection.objects.link(ob)
    C.bake_object(ob, frames, mats)
    ob["shot"] = shot_id
    return ob


# ---------------------------------------------------------------------------------------------- dressing

def prison_rain(mod, camera, cams_path, lens):
    """The stage's rain is still geometry placed for the still camera: under a move it would hang in the air. As in
    package 2's M6: the same rain, falling (scenes/anim_moves/rain.py), along all of this camera's moves."""
    import prison_exterior_set as st
    import prison_exterior_mats as mt
    import rain
    cfg = dict(mod.RAIN[camera])
    for k, v in (("max_radiance", 1.5), ("ambient_density", 0.0), ("ambient_radiance", 0.0)):
        cfg.setdefault(k, v)           # prison_exterior.make_rain's own defaults (the tower's entry leaves them out)
    cfg["cover"] *= 1.25         # as M6: side by side with the still rain ours read sparser
    ob = rain.build(st, mt, cams_path, lens, cfg, mod.FALL, seed=5)
    for n in ("rain_gate", "rain_wall", "rain_tower"):
        o = bpy.data.objects.get(n)
        if o is not None and o is not ob:
            bpy.data.objects.remove(o, do_unlink=True)
    return ob


# ---------------------------------------------------------------------------------------------- settings, textures

def final_settings(spp, n_last):
    import common as C
    sc = bpy.context.scene
    captured = dict(samples=sc.cycles.samples, adaptive_threshold=sc.cycles.adaptive_threshold,
                    adaptive_min_samples=sc.cycles.adaptive_min_samples, exposure=sc.view_settings.exposure,
                    look=sc.view_settings.look, view=sc.view_settings.view_transform,
                    denoiser=sc.cycles.denoiser, max_bounces=sc.cycles.max_bounces,
                    world=(sc.world.node_tree.nodes["Background"].inputs[1].default_value
                           if sc.world and sc.world.node_tree and "Background" in sc.world.node_tree.nodes else None))
    min_k = captured["adaptive_min_samples"] / max(1, captured["samples"])
    sc.cycles.samples = spp
    sc.cycles.adaptive_min_samples = int(round(spp * min_k))
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = True
    sc.cycles.use_animated_seed = True
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.resolution_percentage = 100
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5          # 180 degrees
    sc.render.motion_blur_position = "CENTER"
    sc.render.fps, sc.render.fps_base = PL.FPS, 1.0
    sc.frame_start, sc.frame_end = 1, n_last
    sc.render.use_persistent_data = True
    sc.render.threads_mode = "AUTO"
    f = sc.render.image_settings
    f.file_format, f.color_mode, f.color_depth, f.compression = "PNG", "RGB", "8", 15
    sc.render.use_compositing = sc.render.use_compositing      # left as the stage set it
    C.volumes_off_blur()
    sc["film_grade"] = "A (scenes/shoot.py GRADE), applied after render by encode.py"
    sc["spp_k"] = captured["samples"] / 128.0
    sc["min_k"] = min_k
    sc["captured"] = json.dumps(captured)
    return captured


def magic_ext(data):
    if data[:4] == b"\x89PNG":
        return ".png"
    if data[:3] == b"\xff\xd8\xff":
        return ".jpg"
    if data[:4] == b"v/1\x01":
        return ".exr"
    if data[:4] in (b"RIFF",) and data[8:12] == b"WEBP":
        return ".webp"
    if data[:2] in (b"II", b"MM"):
        return ".tif"
    if data[:10] == b"#?RADIANCE" or data[:6] == b"#?RGBE":
        return ".hdr"
    return ".bin"


def externalize_images(blend_path):
    """Every image in use, written once into the shared tex/ folder (content-hash name) and referenced relatively
    from the blend; nothing stays packed. Returns (n images, n new files, bytes new)."""
    os.makedirs(TEX, exist_ok=True)
    rel = os.path.relpath(TEX, os.path.dirname(blend_path))
    n = new = nbytes = 0
    names = set()
    for img in list(bpy.data.images):
        if img.name in ("Render Result", "Viewer Node") or img.users == 0:
            continue
        data = None
        if img.packed_file is not None:
            data = bytes(img.packed_file.data)
        elif img.source == "FILE" and img.filepath:
            fp = bpy.path.abspath(img.filepath)
            if os.path.exists(fp) and not fp.startswith(TEX + os.sep):
                data = open(fp, "rb").read()
            elif fp.startswith(TEX + os.sep):
                img.filepath = "//" + os.path.join(rel, os.path.basename(fp))
                names.add(os.path.basename(fp))
                n += 1
                continue
            else:
                log(f"WARNING image {img.name}: file missing {fp}")
                continue
        else:
            continue          # generated, unmodified: rebuilt from its settings on load
        name = hashlib.sha256(data).hexdigest()[:20] + magic_ext(data)
        dst = os.path.join(TEX, name)
        if not os.path.exists(dst):
            tmp = dst + f".{os.getpid()}.part"
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, dst)
            new += 1
            nbytes += len(data)
        if img.packed_file is not None:
            img.unpack(method="REMOVE")
        img.source = "FILE"
        img.filepath = "//" + os.path.join(rel, name)
        names.add(name)
        n += 1
    return n, new, nbytes, sorted(names)


# ---------------------------------------------------------------------------------------------- the capture

def finish(mod, stage, camera, shots, spec, out_blend, t0):
    sc = bpy.context.scene
    for h in list(bpy.app.handlers.render_pre):
        try:
            h(sc, None)
        except Exception as e:  # a handler that fails here would have failed in the plate's render too
            log(f"render_pre handler {getattr(h, '__name__', h)} failed: {e!r}")
    bpy.context.view_layer.update()
    cam = sc.camera
    M0 = cam.matrix_world.copy()
    focus_ob = cam.data.dof.focus_object if cam.data.dof.use_dof else None
    focus_pt = focus_ob.matrix_world.translation.copy() if focus_ob is not None else None
    log(f"captured {stage}/{camera} in {time.time() - t0:.0f} s: {sc.cycles.samples} spp, adaptive "
        f"{sc.cycles.adaptive_threshold}, exposure {sc.view_settings.exposure}, look {sc.view_settings.look}, lens "
        f"{cam.data.lens}, shift ({cam.data.shift_x:.3f}, {cam.data.shift_y:.3f}), dof {cam.data.dof.use_dof} "
        f"focus {focus_ob.name if focus_ob else None} f/{cam.data.dof.aperture_fstop}")
    import moves as MV
    MV.prune_hidden(keep=(cam.name,))
    MV.remove_dark_lights()
    aim = cam.constraints[0].target if cam.constraints else None
    for c in list(cam.constraints):
        cam.constraints.remove(c)
    if aim is not None and aim.type == "EMPTY" and not aim.children:
        bpy.data.objects.remove(aim, do_unlink=True)
    if stage == "prison_exterior":
        # the stage's still rain: ribbons turned to the plate camera, replaced below by falling rain (prison_rain);
        # gone before the moves are solved, or every move would see their backs (the material stays for the new rain)
        for n in ("rain_gate", "rain_wall", "rain_tower"):
            o = bpy.data.objects.get(n)
            if o is not None:
                bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    plate = dict(matrix=[list(r) for r in M0], lens=cam.data.lens, shift=[cam.data.shift_x, cam.data.shift_y],
                 fstop=cam.data.dof.aperture_fstop, dof=cam.data.dof.use_dof,
                 focus=focus_ob.name if focus_ob is not None else None, clip=[cam.data.clip_start, cam.data.clip_end])
    recs, cams = [], []
    path = []
    lenses = []
    for shot in shots:
        ts = time.time()
        rec, mats, optics = solve(sc, dg, shot, M0, cam, stage, focus_pt)
        ob = make_camera(shot["id"], cam, mats, optics, list(range(1, shot["last"] + 1)))
        cams.append(ob)
        recs.append(rec)
        for m in mats[::13]:
            fwd = m.to_3x3() @ Vector((0, 0, -1))
            path.append((tuple(m.translation), tuple(m.translation + fwd * 10.0)))
        lenses.append(optics[0])
        log(f"{shot['id']}: {rec['move']} about {rec['pivot_how']} {rec['pivot_dist']} m, lens {rec['lens']} mm, "
            f"speed {rec['speed']} %/s (target {rec['target']}), travel {rec['travel_m']} m, capped {rec['capped']}, "
            f"shrinks {rec['shrinks']}, fallback {rec['fallback']} ({time.time() - ts:.0f} s)")
    if stage == "prison_exterior":
        prison_rain(mod, camera, path, float(np.mean(lenses)))
    sc.camera = cams[0]
    bpy.data.objects.remove(cam, do_unlink=True)
    n_last = max(s["last"] for s in shots)
    captured = final_settings(128, n_last)
    sc["anim3"] = json.dumps({s["id"]: dict(cam=f"cam_{s['id']}", first=1, last=s["last"], cut=s["cut"])
                              for s in shots})
    bpy.data.orphans_purge(do_recursive=True)
    os.makedirs(os.path.dirname(out_blend), exist_ok=True)
    n_img, n_new, b_new, tex_names = externalize_images(out_blend)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True, relative_remap=False)
    missing = [i.name for i in bpy.data.images if i.users and i.source == "FILE"
               and not os.path.exists(bpy.path.abspath(i.filepath))]
    size = os.path.getsize(out_blend)
    log(f"saved {out_blend} ({size / 1e6:.1f} MB; {len(bpy.data.objects)} objects; {n_img} images -> tex/, "
        f"{n_new} new files {b_new / 1e6:.1f} MB; missing {missing or 'none'})")
    os.makedirs(RECORDS, exist_ok=True)
    with open(os.path.join(RECORDS, f"{stage}__{camera}.json"), "w") as f:
        json.dump(dict(stage=stage, camera=camera, blend=os.path.relpath(out_blend, PKG), blend_mb=round(size / 1e6, 2),
                       captured=captured, spec={k: (list(v) if isinstance(v, tuple) else v) for k, v in spec.items()
                                                if isinstance(v, (int, float, str, tuple, list, bool))},
                       plate=plate, shots=recs, textures=tex_names, built=time.strftime("%Y-%m-%d %H:%M:%S")), f,
                  indent=1)
    DONE["saved"] = True


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    stage, camera = a[0], a[1]
    only = a[a.index("--only") + 1].split(",") if "--only" in a else None
    shots = PL.combos(only).get((stage, camera))
    if not shots:
        raise SystemExit(f"no plate shots on {stage}/{camera}")
    if stage in FILTER_ENV:
        os.environ[FILTER_ENV[stage]] = camera
    out_blend = os.path.join(PKG, PL.blend_rel(stage, camera))
    import setkit as sk
    t0 = time.time()
    sk.reset()
    mod = importlib.import_module(stage)
    mod.build(cast=True)
    log(f"stage {stage} built in {time.time() - t0:.0f} s")
    sc = bpy.context.scene
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 4
    c = mod.CAMERAS[camera]
    # scenes/shoot.py's camera block, verbatim in effect
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    focus = c.get("focus")
    focus = focus if focus and focus in bpy.data.objects else None
    optics = {"clip_end": c["clip_end"]} if "clip_end" in c else {}
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=focus, fstop=c.get("fstop", 4.0), **optics)
    cam["stage_camera"] = camera
    threshold = c.get("noise_threshold", getattr(mod, "NOISE_THRESHOLD", None))
    sampling = {} if threshold is None else {"noise_threshold": float(threshold)}
    real_ops_render = bpy.ops.render

    class Shim:
        def __getattr__(self, k):
            if k == "render":
                def intercept(*args, **kw):
                    bpy.ops.render = real_ops_render
                    finish(mod, stage, camera, shots, c, out_blend, t0)
                    raise CaptureDone()
                return intercept
            return getattr(real_ops_render, k)

    bpy.ops.render = Shim()
    try:
        sk.render(os.path.join(PL.OUT, "tmp", f"capture_{stage}_{camera}.png"), 128, (1920, 1080),
                  exposure=c.get("exposure", getattr(mod, "EXPOSURE", -2.0)), **sampling)
    except CaptureDone:
        log(f"{stage}/{camera} done in {time.time() - t0:.0f} s")
        return
    except BaseException as e:
        # the stage hook's own `finally` restores what it changed for the render, and can trip over an object this
        # script deleted after saving: once the file is saved that is harmless
        if DONE["saved"]:
            log(f"{stage}/{camera} done in {time.time() - t0:.0f} s (the stage hook's clean-up after the save: {e!r})")
            return
        raise
    finally:
        bpy.ops.render = real_ops_render
    raise SystemExit(f"{stage}/{camera}: the stage's render path never reached bpy.ops.render.render")


if __name__ == "__main__":
    main()
