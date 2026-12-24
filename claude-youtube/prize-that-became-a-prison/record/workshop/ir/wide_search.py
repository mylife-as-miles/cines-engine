"""Build once (with cast) and compare variants of the wide (camera, Dawn's spot, the officer's gesture) by projection
and ray casts. No render."""
import os
import sys

PROJ = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, os.path.join(PROJ, "..", "noir-kit"))
sys.path.insert(0, os.path.join(PROJ, "scenes"))
sys.path.insert(0, os.path.join(PROJ, "scenes", "stages"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import rigged  # noqa: E402

sk.reset()
import inspection_room as ir  # noqa: E402
ir.build(cast=True)
import layout_lib as L  # noqa: E402

sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
H = ir._STATE["holders"]
A, D, B = H["OfficerA"], H["Dawn"], H["OfficerB"]

CAMS = {
    "C1": dict(loc=(2.55, -2.3, 2.35), aim=(-0.3, 0.55, 0.75), lens=20),
    "C2": dict(loc=(2.75, -2.0, 2.35), aim=(-0.3, 0.5, 0.75), lens=20),
    "C3": dict(loc=(2.75, -2.45, 2.4), aim=(-0.3, 0.5, 0.72), lens=20),
    "C4": dict(loc=(2.6, -2.12, 2.4), aim=(-0.3, 0.5, 0.72), lens=19),
}
GEST = {
    "Rarm": {"head": (14, -4), "chest": (4, -3), "r_arm": (30, 14, 55), "l_arm": (6, 5, 14), "fingers": 42},
    "Larm": {"head": (16, 8), "chest": (4, 3), "l_arm": (45, 18, 35), "r_arm": (6, 5, 14), "fingers": 42},
}
DAWNS = {"d32": (0.32, -0.80), "d15": (0.15, -0.80)}

ir.apply_camera("wide")
for gname, pose in GEST.items():
    rigged.pose_figure(A, pose)
    for dname, dxy in DAWNS.items():
        ir.DAWN = dxy
        D.location.x, D.location.y = dxy
        D.rotation_euler.z = __import__("math").radians(ir.facing(dxy, ir.OFFICER_A))
        ir.block("ch00")
        for cname, c in CAMS.items():
            cam = L.camera(c)
            print(f"\n##### gesture {gname} dawn {dname} cam {cname} {c}")
            L.report_people(cam, H, ("head", "neck", "hand_fk.L", "hand_fk.R", "f_middle.03.L", "f_middle.03.R"))
            L.report_props(cam, ("dawn-suitcase", "handbag-tote", "extra-bag-closed", "xray-scanner"))
            L.ascii(cam, 64, 24)
