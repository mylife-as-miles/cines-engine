"""Stage: the girl's bedroom in the family home in Garden City, Utah, kept as it was (Ch 02 "The Day She Disappeared":
"a phone that goes silent and belongings left behind"; Ch 04 "The Search Did Not Stop": "her room in Utah,
unchanged").

A teenager's room at the end of dusk, still and cared for: the bed made under the window, the desk lamp on, a
charging cable lying on the desk with nothing at its end, the backpack slumped on the rug against the chair, a jacket
hung over the chair's back. No people, no photographs, no posters, no name, no words anywhere; nothing that
identifies her or the real house. `cast` is ignored.

Light (all cold; amber belongs only to the film's signal, and there is none here): the dusk through the window and
its roller shade (blue), the desk lamp (a cold-white LED task lamp: the room's one island, its pool on the desk where
the phone would lie), the hall's frosted ceiling light through the open door (a wedge of cold white on the floor),
and a weak blue fill so the shadows stay readable. A thin haze gives the light a shape.

Cameras (beat):
  wide      02-06, 02-07 (insert), 04-12: the room from the doorway, low standing eye line, a quarter turned: the
            bed's foot at right, the chair with the jacket and the lit desk at left, the window's blue over the made bed
  cable     02-08: low across the desk top: the cable's plug lying in the lamp's pool, nothing on its end, the empty
            place beside it; the window soft beyond
  backpack  02-09: low on the rug: the backpack slumped against the chair, the jacket's sleeve and hem above it,
            the lamp-lit desk behind
  doorway   02-20: from the hall, the door half open, the room beyond in blue, the hall light's line on the floor
  window    02-07 (added: a true insert in place of a crop of the wide): the window's blue over the made bed,
            the pillows and the shade

    <bpy python> -I scenes/shoot.py -- girl_room <cam|a,b|all> out.png [--res 1280x720 --spp 64]

The door's angle is set per camera (half open from the hall, nearly fully open for the shots inside). Built in
girl_room_set.py (shell, door, window, furniture, lamp, lights), girl_room_props.py (cloth, pillows, backpack,
cable, books) and girl_room_mats.py (materials). A wrapper on setkit.render applies each camera's door angle,
light trims and haze, and this stage's render settings.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import girl_room_set as st  # noqa: E402
import girl_room_props as pr  # noqa: E402

EXPOSURE = -1.5

FOCUS = {
    "fx_wide": (1.05, 2.75, 0.8),
    "fx_pack": (1.03, 2.57, 0.26),
    "fx_door": (2.55, 1.3, 0.3),
    "fx_window": (2.25, 3.3, 0.85),
}

CAMERAS = {
    "wide": dict(loc=(2.78, 0.2, 1.42), aim=(1.1, 3.1, 0.78), lens=24, focus="fx_wide", fstop=5.6, beat="02-06, 02-07, 04-12",
                 door=84.0),
    "cable": dict(loc=(0.55, 2.8, 0.93), aim=(1.0, 3.22, 0.765), lens=50, focus="cable_plug", fstop=3.5, beat="02-08",
                  door=84.0),
    "backpack": dict(loc=(2.15, 1.15, 0.36), aim=(1.0, 2.55, 0.45), lens=35, focus="fx_pack", fstop=4.0, beat="02-09",
                     door=84.0),
    "doorway": dict(loc=(3.05, -1.0, 1.25), aim=(2.0, 2.6, 0.5), lens=30, focus="fx_door", fstop=5.6, beat="02-20",
                    door=50.0),
    "window": dict(loc=(1.3, 1.2, 1.05), aim=(2.3, 3.5, 1.2), lens=35, focus="fx_window", fstop=4.0, beat="02-07",
                   door=84.0),
}
# light trims per camera (factor on each light's built energy); haze density per camera
TRIMS = {}
HAZE = {}
HAZE_DEFAULT = 0.003
_STATE = {"base": {}}


# ---------------------------------------------------------------- per-camera hook
def which_camera():
    cam = bpy.context.scene.camera
    if cam is None:
        return None
    if cam.get("stage_camera") in CAMERAS:
        return cam["stage_camera"]
    for n, c in CAMERAS.items():
        if (cam.location - Vector(c["loc"])).length < 1e-3:
            return n
    return None


def apply_camera(name):
    cfg = CAMERAS.get(name, {})
    sc = bpy.context.scene
    if sc.camera is not None:
        sc.camera.data.clip_start, sc.camera.data.clip_end = 0.02, 120.0
    st.set_door(cfg.get("door", 84.0))
    for n, ob in st.LIGHTS.items():
        base = _STATE["base"].setdefault(n, ob.data.energy)
        ob.data.energy = base * TRIMS.get(name, {}).get(n, 1.0)
    hz = bpy.data.objects.get("room_haze")
    dens = HAZE.get(name, HAZE_DEFAULT)
    if hz is not None:
        hz.hide_render = dens <= 0.0
        pv = next(n for n in hz.active_material.node_tree.nodes if n.type == "PRINCIPLED_VOLUME")
        pv.inputs["Density"].default_value = max(dens, 0.0)
    bpy.context.view_layer.update()
    print(f"GIRLROOM camera {name or '?'}: beat {cfg.get('beat', '?')}, door {cfg.get('door', 84.0)} deg, haze {dens}",
          flush=True)


def _render(out, samples=64, res=(1920, 1080), exposure=-0.2, world=0.0, noise_threshold=None):
    """setkit.render with this stage's sampling: the denoiser fed albedo and normals with an accurate prefilter (the
    dark gradients of walls and cloth blotch otherwise), eight bounces (the room is lit largely by what comes back
    off the desk, the bed and the floor), indirect clamped, and a tighter adaptive threshold for finals."""
    import time
    sc = bpy.context.scene
    w = bpy.data.worlds.new("world")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = world
    final = res[0] >= 1280
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = (0.015 if final else 0.03) if noise_threshold is None else noise_threshold
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    sc.cycles.denoising_prefilter = "ACCURATE"
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.volume_bounces = 0
    sc.cycles.sample_clamp_indirect = 3.0
    sc.cycles.blur_glossy = 0.5
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"
    looks = [lk.identifier for lk in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items]
    sc.view_settings.look = "AgX - Base Contrast" if "AgX - Base Contrast" in looks else "None"
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = out
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {res[0]}x{res[1]} {samples} samples: {time.time() - t0:.1f} s", flush=True)


def install_hook():
    orig = getattr(sk.render, "_orig", sk.render)

    def render(out, samples=64, res=(1920, 1080), exposure=-0.2, world=0.0, noise_threshold=None):
        name = which_camera()
        apply_camera(name)
        report_camera(name, res)
        return _render(out, samples, res, exposure, world, noise_threshold)
    render._orig = orig
    sk.render = render


# ---------------------------------------------------------------- framing report (no render needed)
def marks():
    bpy.context.view_layer.update()
    ob = bpy.data.objects
    w = st.WIN
    pts = {
        "lamp mouth": ob["lamp_shade"].matrix_world @ Vector((0, 0, 0.14)),
        "lamp base": Vector((*st.LAMP_BASE, st.DESK["top"])),
        "plug": ob["cable_plug"].matrix_world.translation,
        "phone spot": Vector((*st.PHONE_SPOT, st.DESK["top"])),
        "window TL": Vector((w["cx"] - w["w"] / 2, st.R["y1"], w["z1"])),
        "window BR": Vector((w["cx"] + w["w"] / 2, st.R["y1"], w["z0"])),
        "bed foot L": Vector((st.BED["x0"], st.BED["y0"], 0.0)),
        "bed foot R": Vector((st.BED["x1"], st.BED["y0"], 0.0)),
        "pillow top": Vector((2.25, 3.45, 1.02)),
        "pack top": ob["pack_body"].matrix_world @ Vector((0, 0, 0.43)),
        "pack base": ob["pack_body"].matrix_world @ Vector((0, 0, 0.0)),
        "chair rail": ob["chair_toprail"].matrix_world.translation,
        "chair foot": ob["chair"].matrix_world @ Vector((0.175, -0.155, 0.0)),
        "door edge top": ob["door_pivot"].matrix_world @ Vector((-0.815, 0, 2.02)),
        "door edge foot": ob["door_pivot"].matrix_world @ Vector((-0.815, 0, 0.0)),
        "hall dome": Vector((*st.HALL_LIGHT, st.R["h"] - 0.05)),
        "stand": Vector(((st.STAND["x0"] + st.STAND["x1"]) / 2, st.STAND["y0"], st.STAND["h"])),
    }
    return pts


def report_camera(name, res):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    if sc.camera is None:
        return
    rows = []
    for k, p in marks().items():
        v = world_to_camera_view(sc, sc.camera, p)
        inside = v.z > 0 and 0 <= v.x <= 1 and 0 <= v.y <= 1
        rows.append(f"{k} {v.x:.2f},{v.y:.2f}{'' if inside else ' OUT'}")
    print(f"GIRLROOM frame {name}: " + "; ".join(rows), flush=True)


def report_rest():
    """Gaps under the things that should rest on something (negative = sunk in)."""
    ob = bpy.data.objects
    dg = bpy.context.evaluated_depsgraph_get()

    def lowest(o):
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        z = min((o.matrix_world @ v.co).z for v in me.vertices)
        ev.to_mesh_clear()
        return z
    top = st.DESK["top"]
    checks = {"pack_body": st.RUG["t"], "pack_pocket": st.RUG["t"], "cable_plug": top, "cable_tip": top + 0.0015,
              "notebook_board_b": top, "book_a_board_b": top, "bottle": top, "lamp_base": top,
              "chair_leg0": st.RUG["t"], "rug": 0.0, "comforter": None, "throw": None, "jacket": None}
    out = []
    for n, want in checks.items():
        if n in ob:
            z = lowest(ob[n])
            out.append(f"{n} {z:.4f}" + ("" if want is None else f" (gap {z - want:+.4f})"))
    print("GIRLROOM rest: " + "; ".join(out), flush=True)


# ---------------------------------------------------------------- build
def build(cast=True):
    import time
    t0 = time.time()
    st.LIGHTS.clear()
    _STATE["base"] = {}
    st.materials()
    pr.props_materials()
    st.shell()
    st.door()
    st.window()
    st.outside()
    st.closet()
    st.rug()
    st.bed()
    st.nightstand()
    st.desk()
    chair, chair_parts = st.chair()
    st.lamp()
    st.fixtures()
    st.lights()
    pr.desk_things()
    pr.cable()
    pack = pr.backpack()
    t1 = time.time()
    pr.comforter()
    pr.throw()
    pr.pillows()
    pr.jacket(chair_parts + [bpy.data.objects["chair_seat"]], extra=[pack[0]])
    t2 = time.time()
    for n, p in FOCUS.items():
        e = bpy.data.objects.new(n, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = p
    R, H = st.R, st.HALL
    hz = sk.haze((H["x1"] - H["x0"], R["y1"] - H["y0"], R["h"] - 0.02),
                 ((H["x0"] + H["x1"]) / 2, (R["y1"] + H["y0"]) / 2, R["h"] / 2), HAZE_DEFAULT, colour=(0.9, 0.92, 0.95))
    hz.name = "room_haze"
    st.set_door(84.0)
    report_rest()
    install_hook()
    print(f"GIRLROOM build: set {t1 - t0:.1f} s, cloth {t2 - t1:.1f} s, cast ignored ({cast})", flush=True)
