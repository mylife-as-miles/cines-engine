"""Stage: the other player's den (gamer_room) seen from close in front of the monitor, for a shot in which the screen carries real
news footage of the game (v2-05-09). Nobody is in the room; nothing on the desk has a mark or a word.

Camera
  close   the monitor at about three fifths of the frame's width, a little from the right, a microphone on its arm in front of the
          screen's top-left corner, the headphones and the chair's edge dark

    LAYERS_DIR=<dir> <bpy python> -I scenes/shoot.py -- gamer_screen close out.png --nocast [--res 960x540 --spp 32]

Four light groups, kept in LAYERS_DIR as gamer_close.npz, with the screen's corners in gamer_close.json: `room` (the night), `strip`
(the light strip behind the desk), `spill` (white light from the monitor's face: times the picture's own colour it is the light the
picture throws on the desk), `face` (the face itself, white, seen by the camera only: the picture's matte, soft edges included).
tools/photo_clips.py s1 lays the picture in.
"""
import json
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
import gamer_room as gr  # noqa: E402
import gamer_room_props as pr  # noqa: E402
import gamer_room_set as st  # noqa: E402
import light_layers as ll  # noqa: E402

EXPOSURE = gr.EXPOSURE
CAMERAS = {"close": dict(zone="den", loc=(0.173, -0.689, 1.125), aim=(-0.215, 0.86, 0.992), lens=52, focus="fx_screen", fstop=4.0,
                         beat="v2-05-09", who=None)}
WATTS = {"d_hall": 120.0, "d_fill": 9.0, "d_chair": 5.0, "d_books": 1.6, "d_up": 1.5, "d_dn": 1.0, "d_glow": 9.0}
CHAIR = (0.305, 0.03, 140.0)
HEADSET = (-0.045, 0.0)        # moved a little toward the monitor, clear of the chair
HIDE = (0.112, 0.098)          # what the microphone stands in front of, on the screen's face (from its top left, 0..1): a station's label


def microphone():
    """A plain desk microphone on a boom arm, between the seat and the screen's top-left corner."""
    sc = bpy.data.objects["screen_monitor"]
    bpy.context.view_layer.update()
    w, h = pr.SCREEN
    at = sc.matrix_world @ Vector(((HIDE[0] - 0.5) * w, (0.5 - HIDE[1]) * h, 0.0))
    cam = Vector(CAMERAS["close"]["loc"])
    c = at + (cam - at) * 0.20
    ax = Vector((0.93, -0.30, -0.20)).normalized()                         # toward whoever would sit there
    M = st.M
    q = Vector((0, 0, 1)).rotation_difference(ax).to_euler()
    st.cyl("d_boom_body", 0.0255, 0.118, tuple(c - ax * 0.012), M["plastic_black"], rot=q, verts=48, bevel=0.004)
    st.cyl("d_boom_ring", 0.0272, 0.010, tuple(c + ax * 0.040), M["steel"], rot=q, verts=48, bevel=0.002)
    g = pr.superquad("d_boom_foam", 0.0315, 0.0315, 0.040, 0.9, 1.0, M["headset_pad"])
    g.location, g.rotation_euler = tuple(c + ax * 0.070), q
    # the yoke and the arm: up and away to the left, out of the frame
    b = c - ax * 0.045
    j1 = b + Vector((-0.012, -0.004, 0.050))
    j2 = j1 + Vector((-0.42, 0.10, 0.16))
    pr.tube("d_boom_yoke", [tuple(b), tuple((b + j1) / 2 + Vector((-0.012, 0, 0))), tuple(j1)], 0.0065, M["powder_dark"])
    pr.tube("d_boom_arm", [tuple(j1), tuple((j1 + j2) / 2), tuple(j2)], 0.0095, M["powder_dark"])
    st.cyl("d_boom_joint", 0.014, 0.026, tuple(j1), M["powder_dark"], rot=(math.pi / 2, 0, 0.2), verts=32, bevel=0.003)
    pr.tube("d_boom_cable", [tuple(b - ax * 0.02), tuple(b + Vector((-0.05, 0.0, -0.012))), tuple(j1 + Vector((-0.12, 0.03, 0.022))), tuple(j2 + Vector((0, 0, -0.01)))],
            0.0028, M["plastic_black"])


def screen_face():
    """The monitor's face for this shot: even white, seen by the camera only, so that its layer is the picture's matte."""
    m = bpy.data.materials.new("screen matte")
    m.use_nodes = True
    nt = m.node_tree
    em, lp = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeLightPath")
    em.inputs["Color"].default_value = (1, 1, 1, 1)
    nt.links.new(lp.outputs["Is Camera Ray"], em.inputs["Strength"])
    nt.links.new(em.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    m.cycles.emission_sampling = "NONE"
    ob = bpy.data.objects["screen_monitor"]
    ob.data.materials[0] = m
    return ob


def _emits(o):
    if o.type not in ("MESH", "CURVE"):
        return False
    for s in o.material_slots:
        t = s.material.node_tree if s.material else None
        for n in (t.nodes if t else ()):
            if n.type == "EMISSION":
                return True
            if n.type == "BSDF_PRINCIPLED" and (n.inputs["Emission Strength"].is_linked or n.inputs["Emission Strength"].default_value > 0):
                return True
    return False


def light_groups():
    face = screen_face()
    ll.group("face", face)
    glow = st.LIGHTS["d_glow"]
    glow.data.color = (1.0, 1.0, 1.0)
    ll.group("spill", glow)
    for n, o in st.LIGHTS.items():
        if n != "d_glow":
            ll.group("strip" if n.startswith(("d_up", "d_dn")) else "room", o)
    lit = [o for o in st.ZONES["den"] if o is not face and _emits(o)]
    ll.group("strip", *lit)
    print("GAMERSCREEN lit things in `strip`:", [o.name for o in lit], flush=True)
    ll.group("room", *[o for z, obs in st.ZONES.items() if z != "den" for o in obs if _emits(o)])


def install_hook():
    inner = sk.render                                                      # gamer_room's own hook: zones, lights, sampling

    def render(path, spp=64, res=(1920, 1080), exposure=EXPOSURE, **kw):
        kw.setdefault("noise_threshold", None)
        layers = ll.render_layers(inner, spp, res, exposure=exposure, keep="gamer_close", **kw)
        where = os.environ.get("LAYERS_DIR")
        sc = bpy.context.scene
        ob = bpy.data.objects["screen_monitor"]
        w, h = pr.SCREEN
        pins = []
        for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1)):
            p = world_to_camera_view(sc, sc.camera, ob.matrix_world @ Vector((x * w / 2, y * h / 2, 0.0)))
            pins.append([p.x, 1.0 - p.y])
        print("GAMERSCREEN pins", [[round(v, 4) for v in p] for p in pins], flush=True)
        if where:
            with open(os.path.join(where, "gamer_close.json"), "w") as f:
                json.dump(dict(camera="close", res=list(res), spp=spp, exposure=exposure, pins=pins), f, indent=1)
        ll.develop(layers, {"room": 1.0, "strip": 1.0, "spill": 0.3, "face": 0.2}, exposure, path, cold_bloom=None)
    sk.render = render


def build(cast=False):
    gr.CAMERAS.update(CAMERAS)                                             # so that its hook knows this one too (this process only)
    gr.WATTS["close"] = WATTS
    gr.build(False)
    ch = bpy.data.objects["d_chair"]
    ch.location, ch.rotation_euler = (CHAIR[0], CHAIR[1], 0.0), (0, 0, math.radians(CHAIR[2]))
    hs = bpy.data.objects["d_hs"]
    hs.location = (hs.location.x + HEADSET[0], hs.location.y + HEADSET[1], hs.location.z)
    with st.zone("den"):
        microphone()
    light_groups()
    install_hook()
