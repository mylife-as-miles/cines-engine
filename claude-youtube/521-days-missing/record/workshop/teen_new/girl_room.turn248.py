"""Stage: the girl's bedroom in the family home in a small town in Utah.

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
  phone_quilt          v2-01-09: her phone on her quilt at night, from straight above (girl_room_quilt.py, a small set of its own)
  wide_night           v2-02-03: the view of wide_dusk late in the evening: the desk lamp the only warm light, the rest sunk in blue,
                       nothing tidied (girl_room_night.py). It takes the place of wide_dusk, which was too pretty
  wide_night_off       v2-04-06: the same view a year on: the lamp dark, the moon through the window, dust on the desk; the bed made,
                       the drawers shut, her backpack and headphones gone

    <bpy python> -I scenes/shoot.py -- girl_room <cam|a,b|all> out.png [--res 960x540 --spp 24]

In colour since 22 Dec (design/COLOR_V2.md): a warm, loved room, painted in girl_room_color.py. Dusk is rose and violet with
the pale-gold desk lamp as the visible source; dawn is a low peach sun and blue shade. The film's orange belongs to the
signal, and there is none here. Every light is built white and rendered as a layer of its own (light_layers.py); its colour
and strength are in MIX, per camera, so both can be changed without a render (LAYERS_DIR keeps the layers). Built in girl_room_set.py (shell, door, window, furniture, lamp), girl_room_props.py (cloth, pillows, backpack,
cable, books), girl_room_v2.py (closet, chest, console corner, wood, view), girl_room_color.py (paint, cover, plants, fairy
lights) and girl_room_mats.py.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import girl_room_set as st  # noqa: E402
import girl_room_props as pr  # noqa: E402
import girl_room_v2 as v2  # noqa: E402
import girl_room_color as gc  # noqa: E402
import girl_room_quilt as gq  # noqa: E402
import light_layers as ll  # noqa: E402

EXPOSURE = -1.5
FOCUS = {"fx_wide": (1.05, 2.75, 0.8), "fx_door": (0.95, 2.75, 0.6), "fx_window": (1.7, 3.5, 1.1), "fx_console": (1.2, 0.24, 0.43),
         "fx_her": (2.14, 2.30, 1.05)}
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
    # its place is what the phone's own resting on the quilt gives (build); the numbers here are the last build's
    "phone_quilt": dict(loc=(30.0, -0.39, 1.0), aim=(30.0, 0.0, 0.0), lens=50, focus="quilt_screen_phone", fstop=5.6, door=0.0, time="quilt",
                        packed=False),
}
CAMERAS["wide_night"] = dict(CAMERAS["wide_dusk"], time="night")
CAMERAS["wide_night_off"] = dict(CAMERAS["wide_dusk"], time="night", packed=True)      # a year on: as she left it, the bed made
# she is in the room (girl_room_her.py), always from behind. The evening of the last text: from the door's own opening, close behind her, and
# doorway_night: the frame of doorway_dawn_packed as the mother would have seen it the evening before. _off: the same render, her phone dark
CAMERAS["goodnight"] = dict(loc=(2.62, -0.02, 1.42), aim=(1.74, 2.20, 1.00), lens=35, focus="fx_her", fstop=3.2, door=88.0, time="night", packed=False, her=True)
CAMERAS["goodnight_off"] = dict(CAMERAS["goodnight"], plate="goodnight")
CAMERAS["doorway_night"] = dict(CAMERAS["doorway_dawn_packed"], time="night", packed=False, her=True, chair_in=True)
CAMERAS["doorway_night_off"] = dict(CAMERAS["doorway_night"], plate="doorway_night")
# the low sun through the window, per dawn camera: where it falls (the source stands on the line from there through a point
# in the open window, 5 m out), and the point it passes. BEDSUN is the same sun seen by the bed alone, let in steeper, so its
# window-shaped patch lies across the cover as well as the wall
BEAM = {"doorway_dawn_packed": ((0.00, 2.42, 1.12), (2.25, 3.67, 1.62)),
        "window_dawn": ((0.90, 3.20, 0.76), (2.30, 3.67, 1.45)),
        "console_dawn": ((1.20, 0.22, 0.43), (2.25, 3.67, 1.45)),
        "wide_night": ((0.86, 3.20, 0.76), (2.30, 3.67, 1.45))}                    # by night: the moon, across the desk
BEAM["wide_night_off"] = BEAM["goodnight"] = BEAM["doorway_night"] = BEAM["wide_night"]
BEDSUN = ((1.85, 2.72, 0.64), (2.35, 3.67, 1.52))
BEDMOON = ((2.12, 2.42, 0.64), (2.32, 3.67, 1.50))
# the view slides down for a camera that looks from higher up, so its pane shows hills and sky and not only the ground
VIEW_Z = {"doorway_dawn_packed": -2.4, "doorway_night": -2.4}
# light layer -> gain (a number or r, g, b). window: the sky's light through the opening; sky: the view outside and its
# reflections; beam: the low sun; fill: the bounce of the room; lamp; hall; spill: the window's light on the near things;
# wash: the window's light on the left wall and the chest
GOLD, ROSE, VIOLET = (1.25, 0.90, 0.52), (1.26, 0.72, 1.02), (0.86, 0.76, 1.36)      # the lamp; the dusk; its shade
SKYBLUE, PEACH = (0.72, 0.90, 1.40), (1.80, 0.66, 0.22)                              # the dawn's shade; its sun
NIGHT, MOON = (0.12, 0.40, 1.22), (0.46, 0.80, 1.30)                                 # the night's shade; the moon


def g(colour, gain):
    return tuple(c * gain for c in colour)


DAWN = dict(window=g(SKYBLUE, 5.4), sky=3.6, beam=g(PEACH, 55.0), fill=g(SKYBLUE, 7.2), wash=g(SKYBLUE, 1.15))
MIX = {
    "wide_dusk": dict(window=g(ROSE, 1.65), sky=2.8, fill=g(VIOLET, 1.7), lamp=g(GOLD, 6.4), hall=g(GOLD, 0.45), spill=g(ROSE, 0.6),
                      wash=g(VIOLET, 0.58)),
    "cable": dict(window=g(ROSE, 3.0), sky=2.0, fill=g(VIOLET, 4.2), lamp=g((1.18, 0.92, 0.60), 0.78), hall=g(GOLD, 0.2)),
    "doorway_dawn_packed": dict(DAWN, hall=g(GOLD, 0.2)),
    "window_dawn": dict(DAWN, fill=g(SKYBLUE, 9.5)),
    # the sun falls square on this wall and on the walnut: at full strength it turned the wood the signal's orange
    "console_dawn": dict(DAWN, window=g(SKYBLUE, 8.0), beam=g((1.72, 0.78, 0.35), 17.0), fill=g(SKYBLUE, 12.0), wash=g(SKYBLUE, 1.6)),
    # one weak lamp in pale gold; through the window the night
    "phone_quilt": dict(q_lamp=g((1.22, 0.94, 0.62), 6.6), q_window=g((0.10, 0.38, 1.15), 0.8), q_room=g((0.15, 0.38, 1.25), 0.4),
                        q_mouth=g((1.20, 0.88, 0.53), 20.0), q_pane=(2.0, 5.0, 12.0)),
    "wide_night": dict(window=g(NIGHT, 1.3), sky=1.6, far=g((1.25, 0.90, 0.50), 1.0), beam=g(MOON, 3.0), fill=g(NIGHT, 1.6), wash=g(NIGHT, 0.5), lamp=g(GOLD, 4.6)),
    "goodnight": dict(window=g(NIGHT, 1.9), sky=1.9, far=g((1.25, 0.90, 0.50), 1.0), beam=g(MOON, 6.0), fill=g((0.30, 0.42, 0.90), 3.2), wash=g(NIGHT, 0.7), lamp=g(GOLD, 14.0),
                      hall=g(GOLD, 0.30), her=g(GOLD, 2.7), phone=0.0),
    "doorway_night": dict(window=g(NIGHT, 1.9), sky=1.9, far=g((1.25, 0.90, 0.50), 1.0), beam=g(MOON, 6.0), fill=g((0.30, 0.42, 0.90), 3.2), wash=g(NIGHT, 0.8), lamp=g(GOLD, 14.0),
                          hall=g(GOLD, 0.30), her=g(GOLD, 2.7), phone=0.0),
    "wide_night_off": dict(window=g(NIGHT, 2.6), sky=2.2, far=g((1.25, 0.90, 0.50), 1.0), beam=g(MOON, 14.0), fill=g(NIGHT, 2.8), wash=g(NIGHT, 0.9), lamp=0.0),
}
for _k in ("goodnight", "doorway_night"):
    MIX[_k + "_off"] = MIX[_k]
SIGNAL = {"goodnight": {"phone": 9.0}, "doorway_night": {"phone": 9.0}}        # her phone's light, laid on in the film's orange
SOURCES = [os.path.join(HERE, f"girl_room{n}.py") for n in ("", "_set", "_mats", "_props", "_v2", "_color", "_quilt", "_night")]
HERS = {n for n, c in CAMERAS.items() if c.get("her")}
HAZE = 0.0          # 0.004 filled the room in the colour previews: about 1 % of its light, and a third of the render time
S = {}
CACHE = {}


def asked():
    """The cameras on shoot.py's command line (all of them if that cannot be read)."""
    try:
        names = sys.argv[sys.argv.index("--") + 2].split(",")
    except (ValueError, IndexError):
        names = []
    return {n for n in names if n in CAMERAS} or set(CAMERAS)


# ---------------------------------------------------------------- the state of the room, per camera
def which_camera():
    cam = bpy.context.scene.camera
    if cam.get("stage_camera") in CAMERAS:
        return cam["stage_camera"]
    return next(n for n, c in CAMERAS.items() if (cam.location - Vector(c["loc"])).length < 1e-3)


def apart(quilt):
    """phone_quilt has a small set of its own: the room is away for it, and it for the room's cameras."""
    if S.get("apart") != quilt:
        if quilt:
            S["hidden"] = [(o, o.hide_render) for o in S["room"]]
        for o, was in S.get("hidden", ()):
            o.hide_render = quilt or was
        S["apart"] = quilt
    for o in S["quilt"]:
        o.hide_render = not quilt or o.name == "quilt_screen_phone"


def light_layers(name, layers):
    """Each layer that this camera mixes becomes a light group; the lights of the others are out."""
    vl = bpy.context.view_layer
    for k in list(vl.lightgroups):
        vl.lightgroups.remove(k)
    for n, obs in layers.items():
        used = n in MIX[name]
        for o in obs:
            o.hide_render = not used
        if used:
            ll.group(n, *obs)
    vl.update()
    print(f"GIRLROOM {name}: {CAMERAS[name]['time']}, {'packed' if CAMERAS[name]['packed'] else 'as it was'}, layers {ll.groups()}", flush=True)


def apply_camera(name):
    cfg = CAMERAS[name]
    sc = bpy.context.scene
    sc.camera.data.clip_start, sc.camera.data.clip_end = 0.02, 120.0
    apart(name == "phone_quilt")
    if name == "phone_quilt":
        light_layers(name, S["quilt_layers"])
        return
    dawn, packed, night = cfg["time"] == "dawn", cfg["packed"], cfg["time"] == "night"
    st.set_door(cfg["door"])
    v2.set_closet(packed)
    v2.set_drawer(packed)
    later = night and packed                                    # a year on: put in order, and nobody has slept here
    if night:                                                   # pushed to, not shut; a year on: shut
        bpy.data.objects["dresser_drawer1"].location.x = 0.0 if later else 0.045
    if later:
        v2.set_closet(False)
    for o in S["taken"]:
        o.hide_render = packed
    for o in S["night"]:
        o.hide_render = not night or (later and o not in S["far"] and o.name != "night_dust")
    for o in S["by_day"]:
        o.hide_render = night and (not later or o.name.startswith("fairy"))
    ch, tucked = bpy.data.objects["chair"], packed or cfg.get("chair_in", False)
    ch.location = (0.80, 3.05, 0.0) if tucked else (st.CHAIR[0], st.CHAIR[1], st.RUG["t"])
    ch.rotation_euler.z = math.radians(-3.0 if tucked else st.CHAIR[2])
    if S["her"]:
        with_her(cfg, name)
    view = bpy.data.objects["dusk_backdrop"]
    view.data.materials[0] = st.M["night" if night else "dawn" if dawn else "dusk"]
    view.location.z = VIEW_Z.get(name, 0.0)
    L = st.LIGHTS
    if name in BEAM:
        for sun, line in ((L["beam"], BEAM[name]), (L["bedsun"], BEDMOON if night else BEDSUN)):
            to, via = (Vector(p) for p in line)
            d = (via - to).normalized()
            sun.location = via + d * 5.0
            sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    layers = dict(window=[L["dusk_window"]], sky=[bpy.data.objects["dusk_backdrop"]], fill=[L["room_fill"]], beam=[L["beam"], L["bedsun"]], wash=[L["wash"]],
                  lamp=[L["lamp_spot"], L["lamp_bounce"], L["lamp_glow"], bpy.data.objects["lamp_bulb"]],
                  hall=[L["hall_light"], L["hall_fill"], bpy.data.objects["hall_dome"]], spill=[L["window_spill"]])
    if night:
        layers["far"] = S["far"]
    if cfg.get("her"):
        layers.update(S["her_layers"])
    light_layers(name, layers)


def with_her(cfg, name):
    """Her, her quilt and her phone's light, for her cameras alone; her jacket goes with the chair, and the chest is shut."""
    m = bpy.data.objects["mattress"]                               # pressed down under her, the quilt went through it: it lies lower for her
    m["lies"] = m.get("lies", m.location.z)
    m.location.z = m["lies"] - (0.13 if cfg.get("her") else 0.0)
    here = cfg.get("her", False)
    for o in S["her"]:
        o.hide_render = not here or bool(o.get("never"))
    for o in (o for obs in S["her_layers"].values() for o in obs):
        o.hide_render = not here
    if not here:
        return
    bpy.data.objects["night_cover"].hide_render = True
    if cfg.get("chair_in"):
        bpy.data.objects["dresser_drawer1"].location.x = 0.0
        for o in S["by_day"]:                                      # the next morning's picture of this frame has the string of lights
            if o.name.startswith("fairy"):
                o.hide_render = False
    bpy.context.view_layer.update()
    ch = bpy.data.objects["chair"]
    for o in S["night"]:
        if o.name.startswith(("night_jumper", "night_sleeve")):
            o.matrix_world = ch.matrix_world @ S["chair_was"].inverted() @ S["jacket"][o.name]
    dz = VIEW_Z.get(name, 0.0)                                  # the far lights stand at the foot of the hills, wherever those are slid
    for o, z in S["far_z"]:
        o.location.z = z + dz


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
        view = CAMERAS[name].get("plate", name)
        apply_camera(view)
        if view in HERS:
            layers = ll.plate(f"girl_room_{view}_{res[0]}", [*SOURCES, os.path.join(HERE, "girl_room_her.py")], lambda: ll.render_layers(_render, samples, res, exposure, world, noise_threshold), samples,
                              tuple(res), noise_threshold)
            ll.develop(layers, MIX[name], exposure, out, signal=SIGNAL.get(name))
            return
        if view in ("wide_night", "wide_night_off", "phone_quilt"):
            layers = ll.plate(f"girl_room_{view}_{res[0]}", SOURCES, lambda: ll.render_layers(_render, samples, res, exposure, world, noise_threshold), samples, tuple(res), noise_threshold)
            ll.develop(gq.pool(layers) if view == "phone_quilt" else layers, MIX[name], exposure, out)
            return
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
    want = asked()
    S.update(quilt=[], quilt_layers={}, room=[], night=[], by_day=[], far=[], her=[], her_layers={})
    if "phone_quilt" in want:
        optics, S["quilt_layers"] = gq.build()
        CAMERAS["phone_quilt"].update(optics)
        S["quilt"] = list(gq.OBJECTS)
    if want == {"phone_quilt"}:
        install_hook()
        print(f"GIRLROOM build: the quilt alone, {time.time() - t0:.1f} s, nobody in it ({cast})", flush=True)
        return
    st.materials()
    pr.props_materials()
    v2.materials()
    gc.paint()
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
    st.spot("beam", (4.0, 6.0, 3.0), (0.6, 2.4, 0.5), 900.0, st.WHITE, 24.0, 0.3, 0.06)
    st.spot("bedsun", (4.0, 6.0, 3.0), (2.0, 2.4, 0.5), 900.0, st.WHITE, 24.0, 0.3, 0.06)
    st.LIGHTS["window_spill"].data.energy = 8.0
    # the window's light carried to the left wall and the chest, which its own aim leaves black
    st.area("wash", (2.55, 3.35, 1.75), (0.9, 0.9), 20.0, st.WHITE, spread=110, aim=(0.05, 2.2, 0.95))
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
    gc.dress()
    t2 = time.time()
    for n, p in FOCUS.items():
        e = bpy.data.objects.new(n, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = p
    for n in ("shade_pull", "shade_pull_knob"):                 # mirrored in the pane it was a pale speck in the sky
        bpy.data.objects[n].visible_glossy = False
    if HAZE:
        R, H = st.R, st.HALL
        hz = sk.haze((H["x1"] - H["x0"], R["y1"] - H["y0"], R["h"] - 0.02),
                     ((H["x0"] + H["x1"]) / 2, (R["y1"] + H["y0"]) / 2, R["h"] / 2), HAZE, colour=(0.96, 0.88, 0.94))
        hz.name = "room_haze"
    bed = ("comforter", "throw", "pillow", "bed_frame", "headboard", "mattress")

    def lights_only(light, test):
        rc = bpy.data.collections.new(light + "_receivers")
        for ob in bpy.data.objects:
            if ob.type in ("MESH", "CURVE") and test(ob.name):
                rc.objects.link(ob)
        st.LIGHTS[light].light_linking.receiver_collection = rc
    lights_only("window_spill", lambda n: n.startswith(("pack", "chair", "rug")))
    # the wash stands inside the room: on the shade and the curtains beside it, it would draw its own edge
    lights_only("wash", lambda n: not n.startswith(("shade", "curtain", "win_", "sill")))
    lights_only("bedsun", lambda n: n.startswith(bed))
    lights_only("beam", lambda n: not n.startswith(bed))
    if want & ({"wide_night", "wide_night_off"} | HERS):
        import girl_room_night as gn
        S["night"], S["by_day"], S["far"] = gn.build()
        own = ("night_cover", "night_throw", "night_pillow")
        for light, on in (("bedsun", own), ("beam", ("night_jumper", "night_sleeve", "night_dust")), ("wash", own + ("night_jumper", "night_sleeve"))):
            for o in S["night"]:
                if o.name.startswith(on):
                    st.LIGHTS[light].light_linking.receiver_collection.objects.link(o)
        for light in ("lamp_spot", "lamp_bounce", "lamp_glow", "room_fill", "wash"):          # the dust shows in the moon's light alone
            if st.LIGHTS[light].light_linking.receiver_collection is None:
                lights_only(light, lambda n: n != "night_dust")
        if want & HERS:
            her(want & HERS)
    S["room"] = [o for o in bpy.data.objects if o not in set(S["quilt"])]
    install_hook()
    print(f"GIRLROOM build: set {t1 - t0:.1f} s, cloth {t2 - t1:.1f} s, cast ignored ({cast})", flush=True)


def her(asked_for):
    """She is built for one view at a time: how she is turned belongs to the camera."""
    import girl_room_her as gh
    views = {CAMERAS[n].get("plate", n) for n in asked_for}
    view = "goodnight" if "goodnight" in views else "doorway_night"
    if len(views) > 1:
        print("GIRLROOM two views of her asked for at once: she sits as for goodnight", flush=True)
    S["her"], S["her_layers"] = gh.build(view, CAMERAS, S["night"])
    bpy.context.view_layer.update()
    S["chair_was"] = bpy.data.objects["chair"].matrix_world.copy()
    S["jacket"] = {o.name: o.matrix_world.copy() for o in S["night"]}
    S["far_z"] = [(o, o.location.z) for o in S["far"]]
    quilt = gh.G["quilt"]
    for light in ("bedsun", "wash", "lamp_spot", "lamp_bounce", "lamp_glow", "room_fill"):       # what lit the quilt lights this one, and her
        rc = st.LIGHTS[light].light_linking.receiver_collection
        for o in S["her"] if light != "wash" else [quilt]:
            if rc is not None and o.type in ("MESH", "CURVES") and o.name not in rc.objects:
                rc.objects.link(o)
    gh.apart(gh.G["who"], [st.LIGHTS[n] for n in ("dusk_window", "bedsun", "beam", "wash", "room_fill", "lamp_spot", "lamp_bounce", "lamp_glow")])
    gh.shade(gh.G["who"])
    bpy.data.objects["fx_her"].location = gh.G["at"] + Vector((0.0, 0.0, 0.45))


def frame_metadata(name, scene, resolution):
    """Where the edit's camera holds: the phone's display for phone_quilt, the desk lamp's pool for the night pictures."""
    if name == "phone_quilt":
        return {**sk.screen_frame_metadata(name, scene, resolution, bpy.data.objects["quilt_screen_phone"]), "state": "dark"}
    if name in HERS:
        import girl_room_her as gh
        p = world_to_camera_view(scene, scene.camera, gh.G["screen"])
        return {**sk.plate_optics(name, scene, resolution), "hold_px": [round(p.x * resolution[0], 1), round((1 - p.y) * resolution[1], 1)], "hold_m": round(p.z, 3)}
    if CAMERAS[name]["time"] == "night":
        p = world_to_camera_view(scene, scene.camera, Vector((0.92, 3.22, st.DESK["top"])))
        return {**sk.plate_optics(name, scene, resolution), "hold_px": [round(p.x * resolution[0], 1), round((1 - p.y) * resolution[1], 1)], "hold_m": round(p.z, 3)}
    return None
