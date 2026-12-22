"""basement_room at night, three pictures with her (every one from behind, no feature of a face in any):

  play_night (v2-01-02)   the cellar without the moon. A phone she holds before her, hidden by her own back, is the only light: its
                          colours run over the wall in front of her, the edges of her clothes and the slab. No screen, no shape,
                          only colour. States of one render: play_night (the trace of night from the window), play_night_s_teal,
                          _s_violet, _s_red (the same trace with one colour of the phone each).
  call_lit (v2-01-05)     the finished color_call.png, and on it the light of the phone in her hands, in the film's orange. Only that
                          light is rendered; the picture under it is read from the file, so the two register to the pixel.
  call_close (v2-07-04)   from over her shoulder: her hands and the phone, its screen a blank deep orange glow.

Her skin takes no light from the helper lamps; in call_close only her hands are in the frame."""
import math
import os
import subprocess

import bpy  # first
import numpy as np
from mathutils import Matrix, Vector

import basement_room_lit as lit
import light_layers as ll
import room_layers as rl

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = rl.mark(HERE, ("basement_room.py", "basement_room_set.py", "basement_room_mats.py", "basement_room_low.py", "basement_room_lit.py",
                      "basement_room_night.py", "room_layers.py"))
NIGHT = (0.10, 0.30, 0.62)                                                 # what comes through the frosted panes without a moon
# the game's colours (scene linear): each comes a little more from one side of the phone than the other, so the shadows shift
COLOR = {"teal": (0.030, 0.62, 0.60), "violet": (0.30, 0.085, 1.0), "red": (0.95, 0.018, 0.075),
         "signal": (1.0, 0.250, 0.020)}                                     # the other app: her orange takes the game's place (05.07)
SIDES = {"teal": (1.0, 0.45), "violet": (0.40, 1.0), "red": (0.75, 0.70), "signal": (0.80, 0.80)}
EDGE = {"teal": 1.0, "violet": 0.9, "red": 0.55, "signal": 0.60}                           # her plum takes red best and teal least
PLAY = {"frame": 0.55, "night": 2.2, "pane": (0.40, 0.95, 2.2), "phone": 3.4, "wall": 3.4, "edge": 2.6}      # balance without another render
# call_lit: the orange lamps by what they are for, their gains, and how far the picture's own light gives way under them
CALL_LAMPS = {"hands": ("phone_amber", "amber_face_denim"), "hood": ("amber_face_cloth",), "hair": ("amber_face_hair", "amber_edge_hair"),
              "sleeve": ("amber_edge_sleeve", "amber_edge_sleeve_far"), "knee": ("amber_edge_knee",), "floor": ("amber_floor", "amber_crate")}
CALL_GAINS = {"hands": 6.0, "hood": 8.0, "hair": 1.5, "sleeve": 2.4, "knee": 0.9, "floor": 0.75}
CALL_UNDER = (0.22, 0.60, 0.88)
CLOSE = {"shaft": 1.0, "room": 1.0}
CLOSE_LIT = {"screen": 1.0, "spill": 1.0}
PLAY_EXPOSURE, CLOSE_EXPOSURE = -0.5, -0.5
OBJ, G = {}, {}


def skin(who):
    return [o for o in who.objects if "body" in o.name.lower() or any(w in o.name.lower() for w in ("eye", "teeth", "lash", "brow", "tear"))]


def build(who, wall_y, light, linked, aim):
    """Lamps for the three cameras; `wall_y`: the wall before her; `light`, `linked`, `aim` are basement_room's helpers. All are off until show()."""
    c, nrm, (w, l) = who.screen_world()
    f = who.front()
    right, up = Vector((f.y, -f.x, 0.0)), Vector((0, 0, 1))
    no = set(skin(who))
    lit_all = [o for o in bpy.data.objects if o.type in ("MESH", "CURVES", "CURVE") and o not in no]
    hers = {"hair": [o for o in who.objects if o.type == "CURVES" or "scalp" in o.name], "hoodie": [o for o in who.objects if "hoodie" in o.name],
            "denim": [o for o in who.objects if "trousers" in o.name or "shoes" in o.name]}
    print("BASEMENT her objects:", sorted(o.name for o in who.objects), flush=True)
    # play_night: the phone's own light, twice (its left and right half), over her knees and past her on both sides
    G["sides"] = []
    for nm, side, high in (("a", 0.055, 0.17), ("b", -0.055, 0.13)):
        q = light("play_" + nm, "POINT", c + f * 0.13 + right * side + up * high, (1, 1, 1), shadow_soft_size=0.045)
        q["watts"] = 20.0
        linked(q, "receiver", q.name + " on", lit_all)
        q.visible_glossy = False
        G["sides"].append(q)
    # what of it reaches the wall: a pool behind her that dies away upward and to the sides
    walls = [o for o in bpy.data.objects if o.name.startswith("wall_")]
    G["walls"] = []
    for nm, x, z in (("a", -0.98, 0.62), ("b", -0.42, 0.50)):
        q = light("play_wall_" + nm, "POINT", (x, wall_y + 0.80, z), (1, 1, 1), shadow_soft_size=0.10)
        q["watts"] = 6.0
        q.visible_glossy = False
        linked(q, "receiver", q.name + " on", walls)
        linked(q, "blocker", q.name + " stops", walls)
        G["walls"].append(q)
    # its edge on her: the same light where it leaves her outline
    G["edges"] = []
    for nm, k, ahead, side, high, watts in (("hair", "hair", 0.34, 0.26, 0.42, 2.6), ("hair_far", "hair", 0.34, -0.30, 0.36, 2.6), ("sleeve", "hoodie", 0.16, 0.50, 0.16, 14.0),
                                            ("sleeve_far", "hoodie", 0.28, -0.44, 0.12, 12.0), ("knee", "denim", 0.26, 0.34, 0.06, 4.0)):
        q = light("play_edge_" + nm, "POINT", c + f * ahead + right * side + up * high, (1, 1, 1), shadow_soft_size=0.14 if k == "hair" else 0.05)
        q["watts"] = watts
        q.visible_glossy = False
        linked(q, "receiver", q.name + " on", hers[k])
        G["edges"].append(q)
    G["lamps"] = [*G["sides"], *G["walls"], *G["edges"]]
    G["screen"] = (c, nrm, (w, l))


def show(on):
    for q in G.get("lamps", []):
        q.data.energy = q["watts"] if on else 0.0
        q.hide_render = not on


def play_groups(frame, night, pane):
    """`frame`: the glow in the window's opening; `night`: what of it is in the room; `pane`: the frosted glass."""
    rl.groups(dict(frame=[frame], night=night, pane=[pane], phone_a=[G["sides"][0]], phone_b=[G["sides"][1]], wall_a=[G["walls"][0]], wall_b=[G["walls"][1]], edge=G["edges"]))


def play(state, out, samples, res, exposure, noise_threshold=0.03):
    lay = rl.layers("play_night", CODE, samples, res, exposure, noise_threshold, bounces=8)
    gains = {k: PLAY[k] for k in ("frame", "night", "pane")}
    if state != "none":
        col, (a, b) = np.array(COLOR[state], np.float32), SIDES[state]
        gains.update(phone_a=col * a * PLAY["phone"], phone_b=col * b * PLAY["phone"], wall_a=col * a * PLAY["wall"], wall_b=col * b * PLAY["wall"], edge=col * EDGE[state] * PLAY["edge"])
    d = ll.view(rl.mix(lay, gains, air=((12, 0.07), (45, 0.07), (150, 0.06))), exposure)
    ll.write_png(out, d)
    rl.report(out, d, f" ({state})")
    return d


def _gray(path_or_array, size, to):
    """A (h, w) array of 0..1 scaled to `to` = (w, h) by Lanczos, through 16-bit grey."""
    g = np.clip(np.sqrt(np.clip(path_or_array, 0, 1)) * 65535.0 + 0.5, 0, 65535).astype("<u2")          # square-root coded: the dark end keeps its steps
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "gray16le", "-s", f"{size[0]}x{size[1]}", "-i", "-", "-vf", f"scale={to[0]}:{to[1]}:flags=lanczos",
                        "-f", "rawvideo", "-pix_fmt", "gray16le", "-"], input=g.tobytes(), check=True, capture_output=True).stdout
    return (np.frombuffer(r, "<u2").reshape(to[1], to[0]).astype(np.float32) / 65535.0) ** 2


def call_lit(lamps, base, out, samples, res, exposure, noise_threshold=0.03):
    """The finished picture `base` (color_call.png), and on it the light of the phone in her hands: only the orange lamps are
    rendered, white, and laid on after the view transform, so every pixel they do not reach stays as it is."""
    kinds = {}
    for q in lamps:
        q.data.color = (1.0, 1.0, 1.0)
        kinds.setdefault(next(k for k, names in CALL_LAMPS.items() if q.name in names), []).append(q)
    rl.groups(kinds)
    lay = rl.layers("call_lit", CODE, samples, res, exposure, noise_threshold)
    pic = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", base, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    w, h = 1920, 1080
    d = np.frombuffer(pic, np.uint8).reshape(h, w, 3).astype(np.float32) / 255.0
    s = sum(lay[n][..., 0] * g for n, g in CALL_GAINS.items()) * 2.0 ** exposure
    s = _gray(np.minimum(s, 4.0) / 4.0, res, (w, h)) * 4.0
    s = s + ll.bloom(np.minimum(s, 3.0), ((4, 0.12), (16, 0.10), (60, 0.05)))
    a = 1.0 - np.exp(-s)
    a = np.where(a < 0.004, 0.0, a)                                           # (where nothing of it falls, not one step changes)
    o = lit.orange(a).astype(np.float32)
    d = 1.0 - (1.0 - d * (1.0 - a[..., None] * np.array(CALL_UNDER, np.float32))) * (1.0 - o)
    data = np.clip(np.round(d * 255.0), 0, 255).astype(np.uint8).tobytes()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", out], input=data, check=True)
    print(f"BASEMENT call_lit on {os.path.basename(base)}: {100 * float((a > 0).mean()):.1f} % of the picture touched; " + ", ".join(f"{n} {v.max():.2f}" for n, v in lay.items()), flush=True)
