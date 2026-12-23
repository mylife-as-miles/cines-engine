"""Stage: the green desk of evidence_table once more, for the two photographs the FBI published, seen closer and longer.

The man in them is accused, not convicted. The photographs are shown as they are: each file is the plain base colour of a
paper print, lit by an ordinary desk lamp; nothing is painted on them, written under them or laid over them, and no paper
beside them can be read. The files stay outside Git (archive/media/photos/); without them the prints are left out.

Cameras (one render each; tools/photo_clips.py makes the moving shot from it):
  pair     both prints on the blotter from straight above, a flat plate (everything that matters lies in one plane), so a
           camera can move over it exactly: v2-03-02
  late     one print standing against a plain box between blank pages, low, long lens, the green lamp far behind: v2-07-05
  folder   one print clipped to the top of blank pages in an open plain folder: v2-08-06

    LAYERS_DIR=<dir> <bpy python> -I scenes/shoot.py -- evidence_photos pair,late,folder out.png [--res 960x540 --spp 24]

Two light groups: `lamp` (everything the lamp gives, the glow of its glass included) and `room` (the blue night). They are
kept in LAYERS_DIR as photos_<camera>.npz with photos_<camera>.json (where the camera stood), and mixed later.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import setkit as sk  # noqa: E402
import evidence_table as et  # noqa: E402
import evidence_table_mats as mt  # noqa: E402
import evidence_table_paper as pp  # noqa: E402
import light_layers as ll  # noqa: E402

TOP = pp.TOP
EXPOSURE = -1.4
SIZE = {"harmel_1": (0.0915, 0.1064), "harmel_2": (0.0915, 0.1127)}
A4 = (0.210, 0.297)
_NOT = ("layout", "foot", "record", "pen", "pagecam")                     # what of the old desk stays away

PAIR = dict(at=(0.033, -0.2645), high=0.90, wide=0.378)                    # the plate: centre, the camera's height, its width
LATE = (0.050, -0.165, TOP + 0.050)
FOLD = (0.075, -0.2085, TOP)
CAMERAS = {
    "pair": dict(loc=(PAIR["at"][0], PAIR["at"][1], TOP + PAIR["high"]), aim=(PAIR["at"][0], PAIR["at"][1] + 0.0004, TOP),
                 lens=36.0 * PAIR["high"] / PAIR["wide"], focus=None, fstop=8.0, hide=_NOT + ("late", "folder"), haze=0.0, cone=False,
                 level=1.75, hide_lamp=True, lamp=(-0.225, 0.115, -145.0), spot=(52.0, 1.0), no_shade=True, bounce=9.0, table_return=5.0, window=9.0),
    "late": dict(loc=et._orbit((LATE[0] - 0.034, LATE[1], LATE[2]), 0.70, 15.0, 9.0), aim=(LATE[0] - 0.034, LATE[1], LATE[2] + 0.006), lens=85,
                 focus="fx_late", fstop=3.2, hide=_NOT + ("pair", "folder"), haze=0.0, cone=False, level=1.10, hide_lamp=True,
                 lamp=(-0.300, -0.560, -44.0), spot=(38.0, 1.0), bounce=4.0, table_return=0.0, window=14.0, lamp_to=(-0.205, 0.285)),
    "folder": dict(loc=et._orbit(FOLD, 0.475, 75.0, 0.0), aim=FOLD, lens=60, focus="fx_folder", fstop=6.3, hide=_NOT + ("pair", "late"),
                   haze=0.0, cone=False, level=1.45, hide_lamp=True, lamp=(-0.190, 0.165, -145.0), spot=(50.0, 1.0), bounce=7.0, table_return=5.0, window=9.0),
}
for _c in CAMERAS.values():
    _c["exposure"] = EXPOSURE


def print_of(name, group, x, y, turn, lift, seed, under=(), matrix=None):
    """One of the two photographs as a paper print, 0.3 mm thick: dropped flat at (x, y), or standing at `matrix`."""
    m = bpy.data.materials.get(name + " print")
    if m is None:                                                          # the file is not on this machine
        return None
    w, h = SIZE[name]
    shape = pp.sheet_shape(w, h, seed, corners=lift, wave=0.0, bow=0.0005)
    if matrix is None:
        keep, pp.SUPPORT[:] = list(pp.SUPPORT), list(under)
        ob = pp.sheet(f"{group}_{name}", m, w, h, x, y, turn, thick=0.0003, step=0.004, stiff=1, gap=0.0004, shape=shape)
        pp.SUPPORT[:] = keep
    else:
        ob = pp.place_flat(f"{group}_{name}", pp.grid_bm(w, h, 23, 27), Matrix.Translation((0, 0, -50.0)), m, 0.0003, shape=shape, stiff=0,
                           support=False)
        z0 = min(v.co.z for v in ob.data.vertices)
        for v in ob.data.vertices:
            v.co.z -= z0
        ob.matrix_world = matrix
    es = ob.modifiers.new("cut edge", "EDGE_SPLIT")                          # a cut paper edge, not a cushion
    es.split_angle = math.radians(40)
    et.group(group, ob)
    return ob


def clip_over(name, group, x, y, z_front, z_back, turn=0.0):
    """A steel paper clip over a top edge that runs along y: its long loop lies on the print, its two bends show above the
    edge, and the rest of the wire is behind the paper."""
    r = 0.00044
    pts = [(-0.0042, -0.0120), (-0.0042, -0.0215)]
    pts += [(-0.0042 * math.cos(math.radians(a)), -0.0215 - 0.0042 * math.sin(math.radians(a))) for a in range(15, 180, 15)]
    pts += [(0.0042, -0.0215), (0.0042, 0.0006)]
    pts += [(0.0010 + 0.0032 * math.cos(math.radians(a)), 0.0010 + 0.0032 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
    pts += [(-0.0022, 0.0002), (-0.0022, -0.0060)]
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, 4
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    n = len(pts)
    for i, (p, (u, v)) in enumerate(zip(sp.points, pts)):
        back = i >= n - 2
        p.co = (u, v, (z_back if back else z_front) + r, 1.0)
    ob = pp.link(bpy.data.objects.new(name, cu))
    ob.data.materials.append(et.M["clip"])
    ob.matrix_world = Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    et.group(group, ob)
    return ob


def dress():
    """What lies on the desk for each camera."""
    m = et.M
    felt = [o for o in et.G["desk"] if o.name.startswith("blotter")]
    pp.SUPPORT[:] = []
    # pair: the two prints side by side, a hand's breadth between them, each a little turned, a corner standing up
    print_of("harmel_1", "pair", -0.0155, -0.2625, 1.6, (0.0006, 0.0, 0.0030, 0.0004), 41)
    print_of("harmel_2", "pair", 0.1215, -0.2685, -2.6, (0.0, 0.0024, 0.0006, 0.0014), 42)
    # late: a plain box, a print leaning on it, blank pages round it
    yaw = 5.0
    face = LATE[1] + 0.024                                                 # the box's front, y
    et.group("late", pp.doc_box("late_box", m["box"], LATE[0] + 0.070, face + 0.131, 0.0))
    w, h = SIZE["harmel_2"]
    lean = 66.0
    foot = Vector((LATE[0], face - 0.0045 - h * math.cos(math.radians(lean)), TOP + 0.0006))
    mw = (Matrix.Translation(foot) @ Matrix.Rotation(math.radians(-yaw * 0.35), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "X")
          @ Matrix.Translation((0.0, h / 2, 0.0)))
    print_of("harmel_2", "late", 0, 0, 0, (0.0004, 0.0, 0.0022, 0.0006), 47, matrix=mw)
    pp.SUPPORT[:] = list(felt)
    et.group("late", pp.stack("late_pages", m["stack"], -0.115, -0.352, 24.0, n=4, seed=61))
    et.group("late", pp.sheet("late_page", m["paper"], *A4, 0.185, -0.335, -17.0,
                              shape=pp.sheet_shape(*A4, 71, corners=(0.0, 0.0, 0.0, 0.010), wave=0.0009, cockle=0.0010)))
    et.group("late", pp.binder_clip("late_binder", m["binder"], m["clip"], -0.1755, -0.2160, 24.0))
    et.empty("fx_late", tuple(mw @ Vector((0.0, h * 0.10, 0.0005))))
    # folder: open flat, the fold upright at the left, blank pages in its right half and the print clipped to their top edge
    pp.SUPPORT[:] = list(felt)
    fx, fy = -0.0425, -0.3000
    et.group("folder", list(pp.manila_folder("folder_plain", mt.manila("plain folder", (0.50, 0.36, 0.19)), fx, fy, 90.0)))
    px = fx + 0.1175
    for i, (dx, dy, t) in enumerate(((0.0020, -0.0032, 0.25), (0.0004, -0.0040, -0.30), (0.0012, -0.0036, 0.05))):
        top = pp.sheet(f"folder_page{i}", m["stack"], *A4, px + dx, fy + dy, t, stiff=4, shape=pp.sheet_shape(*A4, 81 + i, wave=0.0003))
        et.group("folder", top)
    edge = fy - 0.0036 + A4[1] / 2
    h1 = SIZE["harmel_1"][1]
    pr = print_of("harmel_1", "folder", px + 0.0005, edge - 0.0034 - h1 / 2, 0.0, (0.0012, 0.0016, 0.0002, 0.0002), 53, under=list(pp.SUPPORT))
    bpy.context.view_layer.update()
    z = max((o.matrix_world @ Vector(c)).z for o in ([pr] if pr else [top]) for c in o.bound_box if c[1] > 0)
    clip_over("folder_clip", "folder", px - 0.0335, edge, z + 0.0002, TOP - 0.004, 1.5)
    et.empty("fx_folder", (px, edge - 0.0034 - h1 / 2, z))
    pp.SUPPORT[:] = []


def light_groups():
    lamp = {"lamp_spot", "lamp_glow", "lamp_rim", "lamp arm edge", "lamp_bulb", "green_lamp_light", "green_shade", "table edge return"}
    for o in bpy.context.scene.objects:
        lit = o.type == "LIGHT" or o.name in lamp
        if lit:
            ll.group("lamp" if o.name in lamp else "room", o)
    bpy.data.objects["lamp_spot"].data.shadow_soft_size = 0.035


def move_lamp(to, no_shade=False):
    """The green lamp stands where the old desk has it, or (a camera's `lamp_to`) with its foot at another place. no_shade: only its
    light stays, because the glass would hang over a plate that has to be flat."""
    obs = [o for o in et.G["desk"] if not o.name.startswith("blotter")]
    if "lamp0" not in et._STATE:
        et._STATE["lamp0"] = {o.name: o.matrix_world.copy() for o in obs}
    base = (-0.250, -0.112)
    d = Matrix.Translation((to[0] - base[0], to[1] - base[1], 0.0)) if to else Matrix.Identity(4)
    for o in obs:
        gone = no_shade and o.type != "LIGHT"
        o.matrix_world = (Matrix.Translation((0.0, 0.0, -80.0)) if gone else d) @ et._STATE["lamp0"][o.name]


def install_hook():
    et_render = sk.render                                                  # evidence_table's own hook: hides, lights, haze

    def render(path, spp=64, res=(1920, 1080), exposure=EXPOSURE, **kw):
        name = et.which_camera()
        if name not in CAMERAS:
            return et_render(path, spp, res, exposure=exposure, **kw)
        cfg = CAMERAS[name]
        move_lamp(cfg.get("lamp_to"), cfg.get("no_shade", False))
        layers = ll.render_layers(et_render, spp, res, exposure=exposure, keep="photos_" + name, **kw)
        where = os.environ.get("LAYERS_DIR")
        cam = bpy.context.scene.camera
        bpy.context.view_layer.update()
        if where:
            note = dict(camera=name, res=list(res), spp=spp, exposure=exposure, lens=cam.data.lens, top=TOP,
                        matrix=[list(r) for r in cam.matrix_world], size=SIZE)
            note["prints"] = {o.name: [list(r) for r in o.matrix_world] for o in et.G.get(name, []) if "_harmel_" in o.name}
            with open(os.path.join(where, f"photos_{name}.json"), "w") as f:
                json.dump(note, f, indent=1)
        ll.develop(layers, {"lamp": 1.0, "room": 1.0}, exposure, path, cold_bloom=None)
    sk.render = render


def build(cast=True):
    et.CAMERAS.update(CAMERAS)                                             # so that its hook knows them too (this process only)
    et.build(cast)
    dress()
    light_groups()
    install_hook()
