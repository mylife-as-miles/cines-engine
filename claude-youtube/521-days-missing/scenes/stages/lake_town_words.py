"""lake_town's words: a chapter's title as solid letters standing on the wet road of the street camera (words.py makes the
letters: painted metal, set on the ground, lit by the place). They stand only for a camera whose name ends in _word
(street_night_word); the plain camera renders without them from the same build, seed and state.

What lights them: the moon and the night sky (the cool side), the street lamps ahead of us (a rim, and shadows toward us),
and on their faces one more street lamp of the same row and colour, standing where the row goes on behind the camera. That
lamp shines on the letters alone (Cycles light linking), so that the street round them stays the plain picture.
"""
import math

import bpy

import lake_town_geo as g
import lake_town_mats as mt
import lake_town_set as st
import words

PARTS = []
# rows: (name, text, capitals' height in metres, the middle on the road (x, y)); turned `YAW` degrees from +x, the road runs along x
YAW = 84.0
ROWS = (("title", "GOODNIGHT", 0.69, (35.20, -17.42)),
        ("date", "MAY 29, 2025", 0.172, (38.90, -18.98)),
        ("place", "UTAH", 0.172, (39.17, -16.38)))
LAMP = dict(at=(50.0, -13.6, 7.4), power=13000.0)


def road_z(x, y):
    """The crown of the front street's asphalt (lake_town_set.build_streets)."""
    return -0.148 + 0.075 * max(0.0, 1.0 - ((y - st.SY) / st.HW) ** 2)


def build():
    PARTS.clear()
    with g.into("word"):
        for nm, text, size, at in ROWS:
            PARTS.extend(words.standing(f"word_{nm}", [(text, size, 0.0)], at, YAW, road_z, material=words.paint(f"word paint {nm}", size=size)))
        lit = bpy.data.collections.new("word receivers")
        for o in PARTS:
            lit.objects.link(o)
        li = g.light("word_lamp", "SPOT", LAMP["at"], LAMP["power"], mt.STREET, "word", size=0.16)
        x, y = ROWS[0][3]
        d = (x - LAMP["at"][0], y - LAMP["at"][1], 0.3 - LAMP["at"][2])
        li.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0.0, math.atan2(d[1], d[0]) - math.pi / 2)
        li.data.spot_size, li.data.spot_blend = math.radians(80.0), 0.6
        li.light_linking.receiver_collection = lit
    words.show(PARTS, True)                                        # the collection is switched per camera (lake_town.apply_camera)
