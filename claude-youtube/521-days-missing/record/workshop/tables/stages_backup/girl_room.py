"""Stage: the girl's bedroom in the family home in [home town], Utah.

A teenager's room, still and cared for: the bed made under the window, a desk with a task lamp in the far corner, a
floating shelf of blank-spined books and a snake plant, a chest of drawers, a closet with bifold doors, a low stand under
a wall screen beside the door. No people, no photographs, no posters, no name, no words, no logos; nothing that
identifies her or the real house. No jacket anywhere (V2 puts it in the driveway). `cast` is ignored.

The state travels with the camera (so a still's name says it, and a pair cannot be mismatched):
  time    dusk: blue dusk in the window, the desk lamp on. dawn: cold first light, the lamp off
  packed  the morning after: the backpack and the headphones gone, the closet ajar on empty hangers, the middle drawer of
          the chest half open and half empty, the chair pushed in

Cameras (V2 shots):
  wide_dusk            v2-02-03, v2-04-06 (the same still twice): from the doorway corner, the desk and its lit island on
                       the left third, the bed a diagonal up to the window
  cable                v2-02-06: down the desk top at dusk: the charging cable, its end lying loose, two plain books; no phone
  doorway_dawn_packed  v2-02-07: from the doorway: the open closet, the drawer, the desk, the window, the made bed
  console_dawn         v2-02-08: the low stand under the dark wall screen: the clean rectangle in the dust, an HDMI and a
                       power cable lying loose
  window_dawn          v2-02-13: the window from inside, its light falling across the empty desk

    <bpy python> -I scenes/shoot.py -- girl_room <cam|a,b|all> out.png [--res 960x540 --spp 24]

All light is cold: the film's amber belongs to the signal, and there is none here. Each light is rendered as a layer of its
own (light_layers.py) and mixed per camera in MIX, so a balance can be changed without a render (LAYERS_DIR keeps the
layers). Built in girl_room_set.py (shell, door, window, furniture, lamp), girl_room_props.py (cloth, pillows, backpack,
cable, books), girl_room_v2.py (closet, chest, console corner, wood) and girl_room_mats.py.
"""
import math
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
import girl_room_v2 as v2  # noqa: E402
import light_layers as ll  # noqa: E402

EXPOSURE = -1.5
FOCUS = {"fx_wide": (1.05, 2.75, 0.8), "fx_door": (0.95, 2.75, 0.6), "fx_window": (1.7, 3.5, 1.1), "fx_console": (1.2, 0.24, 0.43)}
CAMERAS = {
    "wide_dusk": dict(loc=(2.6, 0.75, 1.25), aim=(1.27, 3.47, 0.92), lens=26, focus="fx_wide", fstop=5.6, door=84.0,
                      time="dusk", packed=False),
    "cable": dict(loc=(0.85, 2.8, 0.86), aim=(0.971, 3.204, 0.787), lens=50, focus="cable_plug", fstop=5.6, door=84.0,
                  time="dusk", packed=False),
    "doorway_dawn_packed": dict(loc=(3.08, -0.08, 1.58), aim=(1.10, 2.35, 0.74), lens=25, focus="fx_door", fstop=8.0, door=88.0,
                                time="dawn", packed=True),
    "window_dawn": dict(loc=(1.80, 1.05, 1.30), aim=(1.52, 3.55, 1.13), lens=31, focus="fx_window", fstop=5.6, door=20.0,
                        time="dawn", packed=True),
    "console_dawn": dict(loc=(0.80, 1.25, 1.20), aim=(1.14, 0.10, 0.56), lens=32, focus="fx_console", fstop=5.6, door=88.0,
                         time="dawn", packed=True),
}
# the early light through the window, per dawn camera: where it falls (the source stands on the line from there through a
# point in the open lower half of the window, 5 m out), and the point it passes
BEAM = {"doorway_dawn_packed": ((0.62, 2.45, 0.45), (2.20, 3.67, 1.45)),
        "window_dawn": ((0.90, 3.20, 0.76), (2.30, 3.67, 1.45)),
        "console_dawn": ((1.20, 0.22, 0.43), (2.25, 3.67, 1.45))}
# light layer -> gain (a number or r, g, b). window: the sky's light through the opening; sky: the view outside and its
# reflections; beam: the early light; fill: the bounce of a pale room; lamp; hall; spill: the window's light on the near things;
# wash: the window's light on the left wall and the chest
MIX = {
    "wide_dusk": dict(window=2.6, sky=1.5, fill=3.0, lamp=2.2, hall=0.7, spill=1.0, wash=1.0),
    "cable": dict(window=1.5, sky=1.0, fill=1.5, lamp=1.0, hall=0.3),
    "doorway_dawn_packed": dict(window=3.0, sky=1.4, beam=1.0, fill=2.0, hall=0.15, wash=1.0),
    "window_dawn": dict(window=2.5, sky=1.4, beam=1.0, fill=2.0, wash=1.0),
    "console_dawn": dict(window=2.5, sky=1.4, beam=1.0, fill=2.0, wash=1.0),
}
HAZE = 0.004
S = {}
CACHE = {}


# ---------------------------------------------------------------- the state of the room, per camera
def which_camera():
    cam = bpy.context.scene.camera
    if cam.get("stage_camera") in CAMERAS:
        return cam["stage_camera"]
    return next(n for n, c in CAMERAS.items() if (cam.location - Vector(c["loc"])).length < 1e-3)


def apply_camera(name):
    cfg = CAMERAS[name]
    sc = bpy.context.scene
    sc.camera.data.clip_start, sc.camera.data.clip_end = 0.02, 120.0
    dawn, packed = cfg["time"] == "dawn", cfg["packed"]
    st.set_door(cfg["door"])
    v2.set_closet(packed)
    v2.set_drawer(packed)
    for o in S["taken"]:
        o.hide_render = packed
    ch = bpy.data.objects["chair"]
    ch.location = (0.80, 3.05, 0.0) if packed else (st.CHAIR[0], st.CHAIR[1], st.RUG["t"])
    ch.rotation_euler.z = math.radians(-3.0 if packed else st.CHAIR[2])
    bpy.data.objects["dusk_backdrop"].data.materials[0] = st.M["dawn" if dawn else "dusk"]
    vl = bpy.context.view_layer
    for g in list(vl.lightgroups):
        vl.lightgroups.remove(g)
    L = st.LIGHTS
    beam = L["beam"]
    if name in BEAM:
        to, via = (Vector(p) for p in BEAM[name])
        d = (via - to).normalized()
        beam.location = via + d * 5.0
        beam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    layers = dict(window=[L["dusk_window"]], sky=[bpy.data.objects["dusk_backdrop"]], fill=[L["room_fill"]], beam=[beam], wash=[L["wash"]],
                  lamp=[L["lamp_spot"], L["lamp_bounce"], L["lamp_glow"], bpy.data.objects["lamp_bulb"]],
                  hall=[L["hall_light"], L["hall_fill"], bpy.data.objects["hall_dome"]], spill=[L["window_spill"]])
    for n, obs in layers.items():
        used = n in MIX[name]
        for o in obs:
            o.hide_render = not used
        if used:
            ll.group(n, *obs)
    vl.update()
    print(f"GIRLROOM {name}: {cfg['time']}, {'packed' if packed else 'as it was'}, layers {ll.groups()}", flush=True)


def _render(out, samples=64, res=(1920, 1080), exposure=EXPOSURE, world=0.0, noise_threshold=None):
    """setkit.render with this stage's sampling: eight bounces (the room is lit largely by what comes back off the walls,
    the bed and the floor), indirect light clamped. The layers are denoised one by one by light_layers."""
    import time
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new("world")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = world
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "CPU"
    cy.samples = samples
    cy.seed = 11
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = (0.015 if res[0] >= 1280 else 0.03) if noise_threshold is None else noise_threshold
    cy.use_denoising = False
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 8, 5, 3
    cy.transmission_bounces, cy.transparent_max_bounces, cy.volume_bounces = 6, 10, 0
    cy.sample_clamp_indirect, cy.blur_glossy = 3.0, 0.5
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = out
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {res[0]}x{res[1]} {samples} samples: {time.time() - t0:.1f} s", flush=True)


def install_hook():
    orig = getattr(sk.render, "_orig", sk.render)

    def render(out, samples=64, res=(1920, 1080), exposure=EXPOSURE, world=0.0, noise_threshold=None):
        name = which_camera()
        apply_camera(name)
        key = (name, samples, tuple(res))
        if key not in CACHE:
            CACHE.clear()
            CACHE[key] = ll.render_layers(_render, samples, res, exposure, world, noise_threshold, keep=f"girl_room_{name}_{res[0]}")
        ll.develop(CACHE[key], MIX[name], exposure, out)
    render._orig = orig
    sk.render = render


# ---------------------------------------------------------------- build
def build(cast=True):
    import time
    t0 = time.time()
    st.LIGHTS.clear()
    S.clear()
    CACHE.clear()
    st.materials()
    pr.props_materials()
    v2.materials()
    st.shell()
    st.door()
    st.window()
    st.curtains()
    st.outside()
    v2.open_closet()
    v2.dresser()
    v2.console_corner()
    st.rug()
    st.bed()
    st.nightstand()
    st.desk()
    st.shelf()
    st.chair()
    st.lamp()
    st.fixtures()
    st.lights()
    st.spot("beam", (4.0, 6.0, 3.0), (0.6, 2.4, 0.5), 900.0, (0.72, 0.84, 1.0), 24.0, 0.3, 0.10)
    st.LIGHTS["window_spill"].data.energy = 8.0
    # the window's light carried to the left wall and the chest, which its own aim leaves black
    st.area("wash", (2.55, 3.35, 1.75), (0.9, 0.9), 20.0, st.DUSK, spread=110, aim=(0.05, 2.2, 0.95))
    for n in ("hall_wedge", "hall_wedge_bed"):                  # round 1's hall wedge: not in any V2 frame
        bpy.data.objects.remove(st.LIGHTS.pop(n))
    pr.shelf_things()
    pr.cable()
    before = set(bpy.data.objects)
    pr.backpack()
    pack = set(bpy.data.objects) - before
    pr.desk_things()
    S["taken"] = list(pack) + [o for o in bpy.data.objects if o.name.startswith(("phones", "bottle", "notebook"))]
    t1 = time.time()
    v2.rumple(pr.comforter())
    pr.throw()
    pr.pillows()
    t2 = time.time()
    for n, p in FOCUS.items():
        e = bpy.data.objects.new(n, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = p
    R, H = st.R, st.HALL
    hz = sk.haze((H["x1"] - H["x0"], R["y1"] - H["y0"], R["h"] - 0.02),
                 ((H["x0"] + H["x1"]) / 2, (R["y1"] + H["y0"]) / 2, R["h"] / 2), HAZE, colour=(0.9, 0.92, 0.95))
    hz.name = "room_haze"
    rc = bpy.data.collections.new("spill_receivers")
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name.startswith(("pack", "chair", "rug")):
            rc.objects.link(ob)
    st.LIGHTS["window_spill"].light_linking.receiver_collection = rc
    install_hook()
    print(f"GIRLROOM build: set {t1 - t0:.1f} s, cloth {t2 - t1:.1f} s, cast ignored ({cast})", flush=True)
