"""Words in any of the film's places: the whole alphabet, rows that stand on the ground, and lines fixed to a wall.

The letters are the solids of house_exterior_word (its outlines, its paint, its show()); word_glyphs.json adds every other
character (made by tools/word_glyphs.py). A stage builds its words once and switches them with show(), so a camera
renders with and without them from the same build, seed and state, and the edit wipes from one to the other.

    parts = words.standing("title", [("GOODNIGHT", 1.1, 0.0), ("MAY 29, 2025", 0.42, 1.3)], centre=(x, y), yaw=0, ground=lambda x, y: 0.0)
    parts = words.wall("date", [("NOVEMBER 1,", 0.30), ("2026", 0.30)], corner=(x, y, z), right=(1, 0, 0), up=(0, 0, 1), material=m)
    words.show(parts, True)
"""
import json
import math
import random
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

import house_exterior_word as word

_D = json.loads((Path(__file__).resolve().parent / "word_glyphs.json").read_text())
for _k, _v in _D["glyphs"].items():
    word.GLYPHS.setdefault(_k, (_v[0], _v[1]))
for _k, _v in _D["kern"].items():
    word.KERN.setdefault(_k, _v)

show, paint = word.show, word.paint


def width(text, size, tracking=0.035):
    """How wide a line comes out, in metres, for capitals `size` metres tall."""
    return word.layout(text, tracking)[1] * size


def standing(name, rows, centre, yaw, ground, depth=0.26, bevel=0.018, material=None, seed=5, align="c", **k):
    """Rows of standing letters. rows: (text, capital height in metres, metres in front of the first row). align "c" puts
    every row's middle in front of the first one's, "l" lines up their left ends."""
    a, parts, w0 = math.radians(yaw), [], width(rows[0][0], rows[0][1])
    for i, (text, size, ahead) in enumerate(rows):
        side = 0.0 if align == "c" else (width(text, size) - w0) / 2
        c = (centre[0] + math.sin(a) * ahead + math.cos(a) * side, centre[1] - math.cos(a) * ahead + math.sin(a) * side)
        parts += word.build(f"{name}_{i}", text, size, c, yaw, ground, depth=depth, bevel=bevel, material=material, seed=seed + i, **k)
    return parts


def wall(name, rows, corner, right, up, leading=1.42, tracking=0.035, depth=0.10, bevel=0.012, gap=0.05, align="l", material=None, seed=5, tilt=0.0):
    """Lines of solid letters held off a wall, so each throws its shadow on it. corner: the top left corner of the first
    line, on the wall. right: along the wall the way we read; up: up the wall; right x up looks into the room. rows: (text,
    capital height in metres) or (text, capital height, metres from the line above, baseline to baseline)."""
    r, u = Vector(right).normalized(), Vector(up).normalized(); n = r.cross(u).normalized(); rng = random.Random(seed)
    base, parts, y, W = Matrix((r, -n, u)).transposed(), [], 0.0, max(width(t[0], t[1], tracking) for t in rows)
    for i, row in enumerate(rows):
        text, size = row[0], row[1]
        y += size if i == 0 else (row[2] if len(row) > 2 else size * leading)
        letters, w = word.layout(text, tracking); m = material or paint(size=size)
        x0 = {"l": 0.0, "c": (W - w * size) / 2, "r": W - w * size}[align]
        for j, (c, x) in enumerate(letters):
            adv, contours = word.GLYPHS[c]; mid = adv / 2
            me = word._letter(f"{name}_{i}_{j}", [[(q[0] - mid, q[1]) for q in k] for k in contours], size, depth * size, bevel * size, 0.0)
            me.materials.append(m); ob = bpy.data.objects.new(f"{name}_{i}_{j}", me); bpy.context.scene.collection.objects.link(ob)
            p = Vector(corner) + r * (x0 + (x + mid) * size) - u * y + n * ((gap + depth / 2) * size)
            spin = Matrix.Rotation(math.radians(rng.uniform(-0.6, 0.6) * tilt), 3, "Y")
            ob.matrix_world = Matrix.Translation(p) @ (base @ spin).to_4x4()
            parts.append(ob)
    show(parts, False)
    return parts
