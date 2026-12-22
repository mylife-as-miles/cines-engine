"""Stage: the call room with the date on its wall (V2 01.02, 07.01). call_room's wide camera twice more, with solid
letters on the teal wall at the left, so that the date is a thing in the room and not type laid over it.

    wide_word1   NOVEMBER 1, / 2026
    wide_word2   NOVEMBER / FIRST            (NOVEMBER stands in the same place in both)

This is a stage of its own, not two more cameras of call_room, so the plain cameras cannot change by it: call_room.py
knows nothing of the words. The room, the people, the camera, the mix and the seed are all call_room's.

Letters: words.py's (Archivo, as THE ARTICLES in house_exterior), in cream enamel, held off the wall. They are set
narrower than the master (NARROW), because the wall runs away from the camera and the line has to end short of agent_b
with every capital still 90 px tall at 1080.

Their light stands in for the lamp's. The pendant's opal face looks down and never reaches this height, so an unseen area
light falls on the letters alone (light linking), from the lamp's side of the room and nearer the window than the lamp
hangs: the faces are brightest toward the lamp and the shadows fall left and down. For the shadows the same light falls on
the wall alone, twice, once with the letters in its way and once without (shadow linking). Neither is in the picture.
Their ratio is the letters' shadow, and it takes SHADE of the wall's own light away. The corridor's light would throw a
second shadow, toward the lamp; that one is left out.

Nothing else changes. The wall's part of the frame (REGION) is rendered twice from the same camera, seed and samples,
bare and with its letters, and the difference between the two is added to the plain picture (PLAIN, call_room's finished
wide) round the letters only (REACH). Every other pixel is copied from that file, so the edit can wipe from one to the
other. frame_metadata compares the two files and prints the result. So: render call_room's wide first, and these at that
picture's own size, without --deliver.

    python3 tools/room_queue.py add 1 call_room_words wide_word1,wide_word2 out/stages/call_room/color.png --res 1920x1080 --spp 24 --noise-threshold 0.03

frame_metadata: `lines`, the box of each line; `region`, the box of everything that differs from the plain picture.
"""
import os
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import setkit as sk  # noqa: E402
import call_room as room  # noqa: E402
import call_room_layers as ly  # noqa: E402
import call_room_mats as mt  # noqa: E402
import call_room_set as st  # noqa: E402
import words  # noqa: E402

EXPOSURE = room.EXPOSURE
ROWS = {"wide_word1": ("NOVEMBER 1,", "2026"), "wide_word2": ("NOVEMBER", "FIRST")}
CAMERAS = {"wide_word1": dict(room.CAMERAS["wide"], beat="01.02, the date"), "wide_word2": dict(room.CAMERAS["wide"], beat="07.01, the date")}
PLAIN = os.path.join(HERE, "..", "..", "out", "stages", "call_room", "color_wide.png")

# the lines on the wall, in metres: the left wall is x = R.x0 and reads along +Y
SIZE, LEADING = 0.427, 1.35                                    # the capitals' height; baseline to baseline, in heights
LEFT, TOP = -0.955, 2.47                                       # the left edge (y) and the top of the first line (z)
NARROW, SPACE = 0.744, 0.32                                    # letters this much narrower; the space between words
GAP, DEPTH = 0.13, 0.15                                        # off the wall, and thick, in heights
CREAM = (0.84, 0.80, 0.70)

LAMP_AT, LAMP_AIM, LAMP_SIZE = (0.30, 1.50, 2.45), (-3.30, -4.50, 2.15), (0.34, 0.20)
LAMP_COLOUR, LAMP_W = (1.0, 0.80, 0.56), 4900.0
SHADE = 0.70                                                   # how much of the wall's light the letters' shadow takes
HAZE = ((14, 0.02), (60, 0.016))                               # under half of the room's: painted letters, not lit from behind

REGION = (0.0, 0.004, 0.420, 0.470)                            # what is rendered, of the frame: left, top, right, bottom
REACH = 0.029                                                  # of the width: half way out from the letters and their shadow
SOFT = 0.018                                                   # of the width: nothing changes at REGION's right and top edges
S = {}


# ---------------------------------------------------------------- the letters and their light
def letters(name):
    """The two lines as words.py sets them on a wall, then drawn in toward their left edge."""
    keep, words.word.SPACE = words.word.SPACE, SPACE
    try:
        parts = words.wall(name, [(t, SIZE) for t in ROWS[name]], corner=(st.R["x0"], LEFT, TOP), right=(0, 1, 0), up=(0, 0, 1),
                           leading=LEADING, tracking=0.0, depth=DEPTH, gap=GAP, material=S["enamel"])
    finally:
        words.word.SPACE = keep
    for o in parts:
        m = o.matrix_world.copy()
        m.translation.y = LEFT + (m.translation.y - LEFT) * NARROW
        o.matrix_world = m @ Matrix.Scale(NARROW, 4, (1, 0, 0))
    return parts


def link(light, kind, objects):
    """`light` falls on these objects alone (kind "receiver"), or only these stand in its way ("blocker")."""
    col = bpy.data.collections.new(f"{light.name} {kind}")
    for o in objects:
        col.objects.link(o)
    for c in col.collection_objects:
        c.light_linking.link_state = "INCLUDE"
    setattr(light.light_linking, f"{kind}_collection", col)


def build(cast=True):
    room.build(cast=cast)
    S.clear()
    S["enamel"] = mt.satin("word enamel", CREAM, rough=(0.36, 0.52), grime=0.25)
    S["parts"] = {n: letters(n) for n in ROWS}
    every = [o for p in S["parts"].values() for o in p]
    wall, clear = [bpy.data.objects["wall_left"]], [bpy.data.objects["door_rose"]]     # door_rose: in nobody's way
    # only the ratio of the two shade lights counts; they are weak, so that they take few of the wall's samples
    for name, watt, on, way in (("word", LAMP_W, every, every), ("shade_on", 6.0, wall, every), ("shade_off", 6.0, wall, clear)):
        li = st.area(name, LAMP_AT, LAMP_SIZE, watt, LAMP_COLOUR, aim=LAMP_AIM)
        link(li, "receiver", on)
        link(li, "blocker", way)
        ly.group(name, li)
    install_hook()


# ---------------------------------------------------------------- pictures
def read(path):
    size = struct.unpack(">II", open(path, "rb").read(24)[16:24])
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(size[1], size[0], 3)


def write(path, a):
    h, w = a.shape[:2]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", path],
                   input=np.clip(np.rint(a), 0, 255).astype(np.uint8).tobytes(), check=True)


def smaller(a, res):
    """An (h, w, 3) picture made smaller by area, for a preview."""
    def weights(n, m):
        lo, hi = np.arange(m)[:, None] * n / m, (np.arange(m)[:, None] + 1) * n / m
        return (np.clip(np.minimum(hi, np.arange(n) + 1) - np.maximum(lo, np.arange(n)), 0, 1) * m / n).astype(np.float32)
    wy, wx = weights(a.shape[0], res[1]), weights(a.shape[1], res[0])
    return np.stack([wy @ a[..., i].astype(np.float32) @ wx.T for i in range(3)], axis=2)


def plain_picture(res):
    if not os.path.exists(PLAIN):
        raise FileNotFoundError(f"{os.path.normpath(PLAIN)} is needed first: call_room's wide")
    a = read(PLAIN)
    size = (a.shape[1], a.shape[0])
    if size == res:
        return a.astype(np.float32)
    if size[0] < res[0]:
        raise ValueError(f"the plain picture is only {size[0]}x{size[1]}")
    print(f"WORDS a preview: the plain picture, {size[0]}x{size[1]}, made smaller", flush=True)
    return smaller(a, res)


def spread(hit, r):
    """A mask grown by r pixels each way."""
    a = hit.astype(np.int32)
    for ax in (0, 1):
        c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)]), axis=ax)
        i = np.arange(a.shape[ax])
        a = (np.take(c, i + 2 * r + 1, ax) - np.take(c, i, ax) > 0).astype(np.int32)
    return a.astype(np.float32)


# ---------------------------------------------------------------- render
def pixels(res):
    """REGION in pixels of a frame: x0, y0, x1, y1 from the top left."""
    return tuple(int(round(f * n)) for f, n in zip(REGION, (*res, *res)))


def cropped(render, box, res):
    """`render` for this part of the frame alone: the same camera and the same pixels, fewer of them."""
    x0, y0, x1, y1 = box
    W, H = res

    def run(path, *args, **kw):
        r = bpy.context.scene.render
        r.use_border = r.use_crop_to_border = True             # a little over whole pixels: cut or rounded, the same pixels
        r.border_min_x, r.border_max_x = (x0 + 0.1) / W, (x1 + 0.3) / W
        r.border_min_y, r.border_max_y = (H - y1 + 0.1) / H, (H - y0 + 0.3) / H
        try:
            render(path, *args, **kw)
        finally:
            r.use_border = r.use_crop_to_border = False
        with open(path, "rb") as f:
            r.resolution_x, r.resolution_y = struct.unpack(">II", f.read(24)[16:24])     # the size render_layers looks for
    return run


def install_hook():
    orig = sk.render._orig                                     # the kit's own render, under call_room's

    def render(path, *args, **kw):
        sc = bpy.context.scene
        name = room.which_camera()
        cfg = CAMERAS[name]
        sc.camera.data.shift_x, sc.camera.data.shift_y = cfg.get("shift_x", 0.0), cfg.get("shift_y", 0.0)
        res = tuple(args[1] if len(args) > 1 else kw.get("res", (1920, 1080)))
        plain, box, got = plain_picture(res), pixels(res), []
        sc.cycles.sample_clamp_indirect, sc.cycles.use_light_tree, sc.cycles.seed = 6.0, True, 7     # as call_room's
        for who in ("bare", name):                             # the wall without its letters, and with them
            for n, parts in S["parts"].items():
                words.show(parts, n == who)
            got.append(ly.render_layers(cropped(orig, box, res), *args, keep=f"call_room_words_{who}", **kw))
        sc.render.resolution_x, sc.render.resolution_y = res
        S["path"], S["mask"] = path, lay(path, plain, *got, box, kw.get("exposure", EXPOSURE))
    render._orig = orig
    sk.render = render


def lay(path, plain, bare, new, box, exposure, watt=1.0, shade=SHADE):
    """Write the plain picture with the letters on it: round them, the difference between the two parts is added to it.
    Returns where the picture may differ from the plain one."""
    x0, y0, x1, y1 = box
    H, W = plain.shape[:2]
    for n, a in (*bare.items(), *new.items()):
        if a.shape[:2] != (y1 - y0, x1 - x0):
            raise RuntimeError(f"{n} is {a.shape[1]}x{a.shape[0]}, not {x1 - x0}x{y1 - y0}")
    cold = {n: np.asarray(g, np.float32) for n, g in room.MIX["wide"][0].items() if n in new}
    bare, new = ({n: a.astype(np.float32) for n, a in d.items()} for d in (bare, new))
    on, off = (new[n].mean(axis=2) for n in ("shade_on", "shade_off"))
    level = float(np.percentile(off, 90))
    if not level > 0.0:
        raise RuntimeError("the light for the letters' shadow does not reach the wall")
    wall = np.clip(off / (0.1 * level), 0.0, 1.0)[..., None]                           # 1 on the wall, 0 on a letter
    left = 1.0 - shade * (1.0 - np.clip((on + 0.02 * level) / (off + 0.02 * level), 0.0, 1.0))[..., None]
    lit = np.zeros_like(new["word"])
    for n, g in cold.items():
        a = new[n]
        if n in ("hall", "slash"):                             # the corridor's own shadow of the letters is left out
            a = a + wall * (np.maximum(a, bare[n]) - a)
        lit += a * g * left
    lit += new["word"] * watt

    def seen(part):
        """As call_room shows it, on a frame of the picture's height."""
        whole = np.pad(part, ((y0, H - y1), (x0, W - x1), (0, 0)), mode="edge")
        with tempfile.TemporaryDirectory() as t:
            return ly.develop({"part": whole}, {"part": 1.0}, exposure, os.path.join(t, "part.png"), cold_bloom=HAZE)[y0:y1, x0:x1]
    change = (seen(lit) - seen(sum(bare[n] * g for n, g in cold.items()))) * 255.0
    face = new["word"].max(axis=2)
    r = int(round(REACH * W))
    m = ly.blur(spread((face > 0.1 * np.percentile(face, 99)) | (left[..., 0] < 0.96), r), 0.35 * r)
    m = np.clip((m - 0.02) / 0.96, 0.0, 1.0)
    m *= np.clip((x1 - x0 - np.arange(x1 - x0) - 0.5) / (SOFT * W), 0.0, 1.0)[None]
    m *= np.clip((np.arange(y1 - y0) + 0.5) / (SOFT * W), 0.0, 1.0)[:, None]
    out = plain.copy()
    out[y0:y1, x0:x1] += m[..., None] * change
    write(path, out)
    mask = np.zeros((H, W), bool)
    mask[y0:y1, x0:x1] = m > 0
    ys, xs = np.nonzero(mask)
    print(f"WORDS laid over the plain picture; it changes inside x {xs.min()}..{xs.max()}, y {ys.min()}..{ys.max()} of {W}x{H}", flush=True)
    return mask


# ---------------------------------------------------------------- what the edit needs
def compare(a, b, mask):
    """How many pixels of two pictures differ outside `mask`, and by how much at most."""
    d = np.abs(read(a).astype(np.int16) - read(b).astype(np.int16)).max(axis=2)
    d[mask] = 0
    return int((d > 0).sum()), int(d.max())


def frame_metadata(name, scene, resolution):
    optics = sk.plate_optics(name, scene, resolution)          # (evaluates the scene, so the matrices below are current)
    W, H = resolution
    lines = []
    for i, text in enumerate(ROWS[name]):
        px = [world_to_camera_view(scene, scene.camera, o.matrix_world @ Vector(c)) for o in S["parts"][name] if o.name.split("_")[-2] == str(i)
              for c in o.bound_box]
        xs, ys = [p.x * W for p in px], [(1 - p.y) * H for p in px]
        lines.append({"text": text, "box": [round(v, 1) for v in (min(xs), min(ys), max(xs), max(ys))]})
    ys, xs = np.nonzero(S["mask"])
    path = S["path"]
    for a, b in ((PLAIN, path), (PLAIN.replace(".png", "_graded.png"), path.replace(".png", "_graded.png"))):
        if S["mask"].shape == (H, W) and os.path.exists(a) and os.path.exists(b) and read(a).shape[:2] == (H, W):
            n, most = compare(a, b, S["mask"])
            print(f"WORDS {os.path.basename(b)} against {os.path.basename(a)}, away from the letters: {n} pixels differ" + (f", by up to {most}" if n else ""), flush=True)
    return {**optics, "plain": "wide", "lines": lines, "region": [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
            "note": "outside region every pixel is color_wide.png's; the letters' shadows reach a little left of and below the lines' boxes"}
