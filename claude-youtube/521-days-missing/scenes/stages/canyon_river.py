"""Stage: Logan Canyon, Utah, at the end of dusk (Ch 02 "The Day She Disappeared", 02.06-02.08).

A two-lane mountain road with a W-beam guardrail runs along a fast dark river under steep limestone walls and
conifers; the last cold light is a narrow strip of sky between the rims. The allegation is that her phone was thrown
into the river here. Nothing shows a throw, a hand or a person: only the moment after. Rings spread on the slack
water below the bank and a small AMBER glow sinks just under the surface (the signal going out: the film's one
colour, used nowhere else in this stage); a generic dark vehicle (no make) drives on up the canyon, its tail lamps
dull and desaturated, never a red accent, its headlights the only bright light, round the bend ahead.

Cameras (beat ch02; no people in this stage):
  road        wide, low from the bank edge up the canyon: the road curving right along the river, the rail as a
              leading line, the rock cut and the cliffs, the tail lamps small and far ahead at the bend
  rail        standing at the shoulder: the rail close in the right foreground, the river below and beyond, the empty
              shoulder and road on the left
  water       steep, nearly straight down on the black slack water: the rings spreading and the amber glow just under
  water_gone  the same framing a moment later: the rings wide and faint, no glow (a match frame for a straight cut)
  away        long lens down the road: the tail lamps about to pass out of sight behind the rock at the bend

    <bpy python> -I scenes/shoot.py -- canyon_river <cam|all> out.png [--nocast]

Files: canyon_river_geo.py (the canyon as numbers: centre line, cross-section, noise, tree slots, sight lines),
canyon_river_set.py (meshes, lights), canyon_river_mats.py (materials, the shared aerial perspective). A hook on
setkit.render builds the dusk sky as the world and sets, per camera, where the vehicle is, the rings, the glow and
the air.
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, HERE)
import bpy  # noqa: E402

import setkit as sk  # noqa: E402
import canyon_river_geo as g  # noqa: E402

EXPOSURE = -1.2
_ES, _ET = g.EDDY


def _w(s, t, z):
    return tuple(round(float(v), 4) for v in g.to_world(s, t, z))


CAMERAS = {
    # wide from the bank edge just outside the rail, low: the rail runs ahead as a leading line on the right of the
    # river, the road beyond it curves right round the rock spur; the vehicle is small and far ahead at the bend
    "road": dict(loc=_w(-8.0, 11.55, g.ROAD_Z + 1.35), aim=_w(110.0, 15.0, g.ROAD_Z + 10.0), lens=24, focus=None,
                 fstop=5.6, beat="ch02 02.08", vehicle=106.0, rings="gone", glow=False),
    # standing on the shoulder, the beam close at the lower right, looking back down the river
    "rail": dict(loc=_w(48.0, 13.75, g.ROAD_Z + 1.55), aim=_w(8.0, 3.0, 0.2), lens=30, focus=None, fstop=5.6,
                 beat="ch02 02.06", vehicle=None, rings="gone", glow=False),
    # steep down on the slack water by the bank: rings and the amber glow
    "water": dict(loc=_w(_ES + 0.5, 7.75, 7.2), aim=_w(_ES, _ET - 0.1, 0.0), lens=50, focus="phone", fstop=4.0,
                  beat="ch02 02.06-02.07", vehicle=None, rings="spread", glow=True, exposure=-0.5),
    "water_gone": dict(loc=_w(_ES + 0.5, 7.75, 7.2), aim=_w(_ES, _ET - 0.1, 0.0), lens=50, focus="phone", fstop=4.0,
                       beat="ch02 02.07", vehicle=None, rings="gone", glow=False, exposure=-0.5),
    # long lens from far back on the shoulder: the vehicle at the bend, about to pass behind the rock
    "away": dict(loc=_w(-62.0, 13.8, g.ROAD_Z + 1.45), aim=_w(117.0, 18.0, g.ROAD_Z + 1.4), lens=135,
                 focus="vehicle", fstop=5.6, beat="ch02 02.08", vehicle=117.0, rings="gone", glow=False),
}
# the water and water_gone cameras share a framing; tell them apart by name at render time
_ORDER = []

RINGS = {"spread": dict(r0=0.10, r1=1.30, amp=0.4, lam=0.17),
         "gone": dict(r0=1.0, r1=2.3, amp=0.30, lam=0.21)}
SKY = dict(strength=16.0)


def which_camera():
    cam = bpy.context.scene.camera
    if cam is None:
        return None
    if "stage_camera" in cam.keys():
        return cam["stage_camera"]
    for n, c in CAMERAS.items():
        if (cam.location - __import__("mathutils").Vector(c["loc"])).length < 1e-3:
            return n
    return None


def sky_world(strength):
    """Dusk after the sun: a pale cold band low over the canyon's far end, deepening to blue overhead; no warmth."""
    w = bpy.data.worlds.new("dusk")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position, cr.elements[0].color = 0.0, (0.30, 0.37, 0.48, 1)
    cr.elements[1].position, cr.elements[1].color = 1.0, (0.020, 0.032, 0.070, 1)
    e = cr.elements.new(0.12)
    e.color = (0.17, 0.23, 0.34, 1)
    e = cr.elements.new(0.40)
    e.color = (0.06, 0.09, 0.17, 1)
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    # brighter toward the canyon's far end (up the road), where the light went
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    nt.links.new(tc.outputs["Generated"], dot.inputs[0])
    dot.inputs[1].default_value = (0.70, 0.70, 0.0)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.4, 1.0
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.55, 1.6
    nt.links.new(dot.outputs["Value"], mr.inputs["Value"])
    low = nt.nodes.new("ShaderNodeMapRange")
    low.inputs["From Min"].default_value, low.inputs["From Max"].default_value = 0.0, 0.5
    low.inputs["To Min"].default_value, low.inputs["To Max"].default_value = 1.0, 0.0
    nt.links.new(sep.outputs["Z"], low.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    fl = [i for i in mix.inputs if i.type == "VALUE"]
    nt.links.new(low.outputs["Result"], fl[0])
    fl[1].default_value = 1.0
    nt.links.new(mr.outputs["Result"], fl[2])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new([o for o in mix.outputs if o.type == "VALUE"][0], mul.inputs[0])
    mul.inputs[1].default_value = strength
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(mul.outputs[0], bg.inputs["Strength"])
    return w


def apply_camera(name):
    import canyon_river_mats as mt
    import canyon_river_set as st
    cfg = CAMERAS.get(name, {})
    # the vehicle
    s = cfg.get("vehicle")
    root = st.OBJ["vehicle"]
    hide = s is None
    for o in [root] + list(root.children):
        o.hide_render = hide
    if not hide:
        st.place_vehicle(s)
    st.OBJ["beam_haze"].hide_render = hide
    # rings and glow
    nt = mt.M["water_nodes"]
    r = RINGS[cfg.get("rings", "gone")]
    nt.nodes["ring_r0"].outputs[0].default_value = r["r0"]
    nt.nodes["ring_r1"].outputs[0].default_value = r["r1"]
    nt.nodes["ring_amp"].outputs[0].default_value = r["amp"]
    nt.nodes["ring_lambda"].outputs[0].default_value = r["lam"]
    glow = cfg.get("glow", False)
    st.OBJ["phone_light"].data.energy = 2.0 if glow else 0.0
    st.OBJ["phone_glow"].hide_render = not glow
    st.OBJ["phone_halo"].hide_render = not glow
    mt.M["phone_screen"].node_tree.nodes["Emission"].inputs["Strength"].default_value = 0.35 if glow else 0.0
    # the air: the long lens looks through more of it
    if name == "away":
        mt.set_fog(distance=650.0, maximum=0.6)
    else:
        mt.set_fog()
    print(f"CANYON camera {name}: vehicle {s}, rings {cfg.get('rings')}, glow {glow}", flush=True)


def render(out, samples=64, res=(1920, 1080), exposure=-0.2, world=0.0, noise_threshold=0.03):
    """setkit.render with the dusk sky as the world and this stage's per-camera state."""
    name = which_camera()
    apply_camera(name)
    sc = bpy.context.scene
    sc.world = sky_world(SKY["strength"])
    sc.world.cycles_visibility.scatter = False
    cam = sc.camera
    if cam is not None:
        cam.data.clip_start = 0.05
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = min(noise_threshold, 0.02)
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.volume_bounces = 0
    if hasattr(sc.cycles, "volume_step_rate"):
        sc.cycles.volume_step_rate = 4.0
    sc.cycles.sample_clamp_indirect = 3.0
    sc.cycles.blur_glossy = 0.5
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.transmission_bounces = 8
    sc.cycles.transparent_max_bounces = 12
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH"),
                 ("denoising_input_passes", "RGB_ALBEDO_NORMAL")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    looks = [l.identifier for l in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items]
    sc.view_settings.look = "AgX - Base Contrast" if "AgX - Base Contrast" in looks else "None"
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = out
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {res[0]}x{res[1]} {samples} samples: {time.time() - t0:.1f} s", flush=True)


def build(cast=True):
    """No people in this stage: `cast` is ignored."""
    import canyon_river_set as st
    st.build()
    sk.render = render
