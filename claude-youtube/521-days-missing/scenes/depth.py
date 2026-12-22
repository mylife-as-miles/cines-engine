"""What tools/dolly.py needs to move a real camera through a finished picture, from the set itself.

    <bpy python> -I scenes/depth.py -- <stage> <cam,cam> [--moves design/edit/moves.json] [--res 3840x2160] [--out DIR]

Builds the stage exactly as scenes/shoot.py does and writes, per camera, into DIR (out/stages/<stage>):
    .<cam>.depth.exr, <cam>.depth.json   one ray per sample, no light, no blur: metres along the camera's axis; lens, focus, f-number
    <cam>.back0.png, .<cam>.back0.depth.exr, <cam>.back.json   only with --moves {"stage/cam": {move}}: where the move uncovers wide
        strips behind near things, that part of the picture once more, with a camera that starts just behind them (same light, same
        shadows), and its depth. GFXPY is the Python that runs tools/dolly.py.
    --reuse: a depth that is there already is kept, only the second renders are made (the set must not have changed since).
"""
import importlib
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", "noir-kit"), HERE, os.path.join(HERE, "stages")):
    sys.path.insert(0, p)
try: open("/proc/self/oom_score_adj", "w").write("800")                       # first to go if memory runs out
except OSError: pass
import bpy  # noqa: E402

import setkit as sk  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
opt = lambda k, d: a[a.index(k) + 1] if k in a else d
stage, cams = a[0], a[1].split(",")
W, H = (int(v) for v in opt("--res", "3840x2160").split("x"))
OUT = os.path.abspath(opt("--out", os.path.join(HERE, "..", "out", "stages", stage)))
MOVES = json.load(open(opt("--moves", ""))) if "--moves" in a else {}
os.makedirs(OUT, exist_ok=True)

class Done(Exception): pass


TODO, START, real = None, None, sk.render


def through(out, *args, **kw):
    """Every stage puts its own per-camera state on top of setkit.render (who is there, which lamp is on), so all passes go
    through the stage's render step and arrive here."""
    if START: sc.camera.data.clip_start = START
    if TODO is None: return real(out, *args, **kw)
    TODO()
    raise Done


sk.render = through
t0 = time.time()
sk.reset()
mod = importlib.import_module(stage)
mod.build(cast=True)
print(f"DEPTH {stage} built in {time.time() - t0:.0f} s", flush=True)
sc, layer = bpy.context.scene, bpy.context.view_layer


class View:
    """The same module or operator group, with one thing of our own in it."""
    def __init__(self, inner, **own): self.__dict__.update(own, _inner=inner)
    def __getattr__(self, k): return getattr(self._inner, k)


def press(*args, **kw):
    """The render call itself: desert_road, gamer_room and girl_room call it directly and never come past setkit.render."""
    if START: sc.camera.data.clip_start = START
    if TODO is None: return bpy.ops.render.render(*args, **kw)
    TODO()
    raise Done


view = View(bpy, ops=View(bpy.ops, render=View(bpy.ops.render, render=press)))
for m in list(sys.modules.values()):
    if getattr(m, "bpy", None) is bpy and (m is sk or (getattr(m, "__file__", None) or "").startswith(os.path.join(HERE, "stages"))): m.bpy = view


def volume_only(o):
    m = o.active_material
    if o.type != "MESH" or m is None or m.node_tree is None:
        return False
    n = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    return bool(n and n.inputs["Volume"].is_linked and not n.inputs["Surface"].is_linked)


def through(nt):
    """Window glass, a glow or a lamp's cover: partly see-through all over, so one ray a pixel would hit it here and the view
    behind it there. True: mostly clear, look through it; False: mostly there, solid; None: something else (a leaf cut out by
    a picture keeps its shape)."""
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if out is None or not out.inputs["Surface"].is_linked or any(n.type in ("TEX_IMAGE", "GROUP") for n in nt.nodes): return None

    def share(sock):                                                             # how much of the light goes straight on
        if not sock.is_linked: return 0.0
        n = sock.links[0].from_node
        if n.type == "BSDF_TRANSPARENT": return 1.0
        if n.type == "ADD_SHADER": return max(share(n.inputs[0]), share(n.inputs[1]))
        if n.type == "MIX_SHADER":
            f = 0.2 if n.inputs[0].is_linked else n.inputs[0].default_value      # a pane's mirror by the angle: little, seen from the front
            return (1 - f) * share(n.inputs[1]) + f * share(n.inputs[2])
        return 0.0
    k = share(out.inputs["Surface"])
    return None if k == 0 else k > 0.5


SOLID = ("flame", "jar glass", "bar lens", "lamp glass")          # small and clear, but they move with the candle, the car or the lamp, not with the view behind


def plain(m):
    """Only the shape counts: the surface gives plain light, so no lamp, texture or bounce is worked out. Displacement stays;
    cut-out leaves and cards keep their material, or they would turn into solid squares. Returns how to undo it."""
    if m.node_tree is None: return []
    nt = m.node_tree
    clear = False if m.name.split(".")[0] in SOLID else through(nt)
    if clear is not None:
        print(f"DEPTH {m.name}: {'looked through' if clear else 'solid'}", flush=True)
        undo = []
        for o in [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.inputs["Surface"].is_linked]:
            was, e = o.inputs["Surface"].links[0].from_socket, nt.nodes.new("ShaderNodeBsdfTransparent" if clear else "ShaderNodeEmission")
            nt.links.new(e.outputs[0], o.inputs["Surface"])
            undo.append(lambda was=was, o=o, e=e: (nt.links.new(was, o.inputs["Surface"]), nt.nodes.remove(e)))
        return undo
    if any(n.type in ("BSDF_TRANSPARENT", "GROUP") for n in nt.nodes) or any(n.type == "BSDF_PRINCIPLED" and (n.inputs["Alpha"].is_linked or n.inputs["Alpha"].default_value < 1) for n in nt.nodes): return []
    undo = []
    for o in [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]:
        if o.inputs["Surface"].is_linked:
            was, e = o.inputs["Surface"].links[0].from_socket, nt.nodes.new("ShaderNodeEmission"); nt.links.new(e.outputs[0], o.inputs["Surface"])
            undo.append(lambda nt=nt, was=was, o=o, e=e: (nt.links.new(was, o.inputs["Surface"]), nt.nodes.remove(e)))
    return undo


def shape(path, W, H, border=None):
    """The set as plain shapes, one ray in the middle of every sample: depth only. Everything is put back afterwards."""
    cy, r, cam = sc.cycles, sc.render, sc.camera.data
    undo = [f for m in bpy.data.materials for f in plain(m)]
    haze = [o for o in bpy.data.objects if volume_only(o) and o.visible_camera]
    lamps = [(l, l.energy) for l in bpy.data.lights]
    keep = [(o, k, getattr(o, k)) for o, ks in ((cy, ("samples", "use_adaptive_sampling", "use_denoising", "max_bounces", "diffuse_bounces", "glossy_bounces", "transmission_bounces", "volume_bounces", "pixel_filter_type", "filter_width", "texture_limit_render")), (r, ("engine", "use_simplify", "resolution_x", "resolution_y", "resolution_percentage", "filepath", "use_compositing", "use_sequencer")), (cam.dof, ("use_dof",)), (sc, ("compositing_node_group",))) for k in ks]
    im = [(k, getattr(r.image_settings, k)) for k in ("media_type", "file_format", "color_mode", "color_depth")]
    for o in haze: o.visible_camera = False                                      # haze has no surface
    for l, _ in lamps: l.energy = 0
    cam.dof.use_dof = False
    r.engine, r.use_compositing, r.use_sequencer, layer.use_pass_z = "CYCLES", False, False, True
    cy.device, cy.samples, cy.use_adaptive_sampling, cy.use_denoising = "CPU", 1, False, False
    cy.max_bounces = cy.diffuse_bounces = cy.glossy_bounces = cy.transmission_bounces = cy.volume_bounces = 0
    cy.pixel_filter_type, cy.filter_width = "BOX", 0.01                          # every sample at its centre
    r.use_simplify, cy.texture_limit_render = True, "256"                        # only cut-out leaves and hair cards need any texture
    r.threads_mode, r.threads = "FIXED", 4
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath = W, H, 100, path
    s = r.image_settings; s.media_type = "MULTI_LAYER_IMAGE"; s.file_format = "OPEN_EXR_MULTILAYER"; s.color_depth = "32"; s.exr_codec = "ZIP"
    frame_only(border)
    groups = [g.name for g in layer.lightgroups]                                 # one picture for each of them, at this size, is gigabytes
    for g in groups: layer.lightgroups.remove(layer.lightgroups[g])
    t = time.time(); bpy.ops.render.render(write_still=True); print(f"DEPTH {os.path.basename(path)} {W}x{H} {time.time() - t:.1f} s", flush=True)
    frame_only(None)
    for g in groups: layer.lightgroups.add(name=g)
    for k, v in im: setattr(s, k, v)
    for o, k, v in keep: setattr(o, k, v)
    for o in haze: o.visible_camera = True
    for l, e in lamps: l.energy = e
    for f in undo: f()


WHOLE = ("lamp glass",)                                            # a glass in a cage: tools/one_piece.py lets glass, bars and hoops move as one


def pieces(cam):
    """Where each of them stands in the picture: [x0, y0, x1, y1] (0..1 from the top left) and its middle distance."""
    from bpy_extras.object_utils import world_to_camera_view as see
    out = []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or not o.visible_camera or not o.active_material or o.active_material.name.split(".")[0] not in WHOLE: continue
        p = [see(sc, cam, o.matrix_world @ v.co) for v in list(o.data.vertices)[::5]]
        x, y, z = [[q[i] for q in p] for i in range(3)]; w = (max(x) - min(x)) * .09                    # the bars stand a little outside the glass
        if min(z) > 0.1 and max(x) + w > 0 and min(x) - w < 1: out.append([round(v, 5) for v in (min(x) - w, 1 - max(y), max(x) + w, 1 - min(y), (min(z) + max(z)) / 2)])
    return out


def forget():
    """A stage that mixes its picture from light layers keeps the last ones; another camera start needs new ones."""
    for m in list(sys.modules.values()):
        if (getattr(m, "__file__", None) or "").startswith(os.path.join(HERE, "stages")):
            if isinstance(getattr(m, "CACHE", None), dict): m.CACHE.clear()
            if isinstance(getattr(m, "PLATES", None), dict): m.PLATES.clear()                # light_layers.plate()
            if isinstance(getattr(m, "S", None), dict): m.S.pop("layers", None)


def frame_only(b):
    """Render only this part of the picture (x0, y0, x1, y1 from the top left, 0..1), at its place in the full frame."""
    r = sc.render; r.use_border, r.use_crop_to_border = bool(b), False
    if b: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b[0], b[2], 1 - b[3], 1 - b[1]


for n in cams:
    c = mod.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    focus = c.get("focus")
    focus = focus if focus and focus in bpy.data.objects else None
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=focus, fstop=c.get("fstop", 4.0), **({"clip_end": c["clip_end"]} if "clip_end" in c else {}))
    cam["stage_camera"] = n
    optics = sk.plate_optics(n, sc, (W, H))
    optics["blur"] = bool(cam.data.dof.use_dof)
    picture = lambda p: sk.render(p, int(opt("--spp", 16)), tuple(int(v) for v in opt("--final", "1440x810").split("x")), exposure=c.get("exposure", getattr(mod, "EXPOSURE", -2.0)),
                                  noise_threshold=float(c.get("noise_threshold", getattr(mod, "NOISE_THRESHOLD", None)) or 0.03))

    def shapes(path, box=None):
        global TODO
        TODO = lambda: shape(path, W, H, box)
        try: picture(path + ".png")
        except Done: pass
        else: raise RuntimeError("this stage made its picture without a render call: no depth")
        finally: TODO = None

    START = None
    if "--reuse" in a and os.path.exists(os.path.join(OUT, f"{n}.depth.json")): print(f"DEPTH {stage}/{n} kept", flush=True)
    else:
        shapes(os.path.join(OUT, f".{n}.depth.exr"))
        m = cam.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world
        whole = pieces(cam); optics.update(pieces=whole) if whole else None
        json.dump({"stage": stage, "camera": n, **optics, "matrix_world": [list(r) for r in m]}, open(os.path.join(OUT, f"{n}.depth.json"), "w"), indent=1)
    for f in os.listdir(OUT):
        if re.fullmatch(rf"\.?{re.escape(n)}\.back\d*\.(png|json|depth\.exr|depth\.npz)", f): os.remove(os.path.join(OUT, f))
    move = MOVES.get(f"{stage}/{n}")
    if not move: continue
    gone = [o for o in bpy.data.objects if o.visible_camera and re.search(move["hide"], o.name)] if move.get("hide") else []
    for o in gone: o.visible_camera = False                                      # "hide": grass before a wall. It still casts its shadows and shows in glass
    if gone: shapes(os.path.join(OUT, f".{n}.back0.depth.exr"))
    r = subprocess.run([os.environ["GFXPY"], os.path.join(HERE, "..", "tools", "dolly.py"), "strips", OUT, n, json.dumps(move)], capture_output=True, text=True)
    line = next((l for l in r.stdout.splitlines() if l.startswith("STRIPS ")), None)
    if line is None: raise RuntimeError("no strips: " + r.stderr[-600:])
    strips = json.loads(line[7:]); print(f"BACK {stage}/{n}: {strips}", flush=True)
    for i, q in enumerate(strips):
        q["n"], START, t = i, q["start"], time.time()
        if not gone: shapes(os.path.join(OUT, f".{n}.back{i}.depth.exr"), q["box"])
        p = os.path.join(OUT, f"{n}.back{i}.png")
        forget(); frame_only(q["box"]); picture(p)
        frame_only(None); forget()
        big = p.replace(".png", ".big.png")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", f"scale={W // 2}:{H // 2}:flags=lanczos,unsharp=5:5:0.35:5:5:0", "-pix_fmt", "rgb24", big], check=True); os.replace(big, p)
        print(f"BACK {stage}/{n} strip {i} from {q['start']} m on, {time.time() - t:.0f} s", flush=True)
    for o in gone: o.visible_camera = True
    json.dump({"move": move, "strips": strips}, open(os.path.join(OUT, f"{n}.back.json"), "w"), indent=1)
print(f"DEPTH total {time.time() - t0:.0f} s", flush=True)
