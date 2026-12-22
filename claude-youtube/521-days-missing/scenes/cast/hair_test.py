"""Hair checks: open a saved character, regrow its hair with hair.py, render the head at the film's angles and close up.

    flock /tmp/cines_render.lock nice -n 10 $BPY -I hair_test.py -- <cid> <pose> <editor,stone> <out_dir> [shot ...]

Two steps keep the render lock short: "grow" as the look regrows the hair and saves $HAIR_WORK/<cid>-<pose>.blend (no lock
needed, nice -n 15), and HAIR_BUILT=1 renders that file. Without either it does both at once.

Shots: film (the head from the film's own camera, long lens), plus the close views below. HAIR_OLD=1 renders the hair
that is in the file (the before pictures); HAIR_FROM=path opens another .blend;
HAIR_COUNT, SHEET_SAMPLES, HAIR_SIZE, HAIR_TIME (seconds a picture), HAIR_NOISE, HAIR_RIM as numbers. The teen is only framed from behind. No Epic data in this file.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
import hair  # noqa: E402
import sheet  # noqa: E402

FILM = {("teen", "sit_floor"): (158, 0.95), ("teen", "stand"): (180, 1.45), ("teen", "sit_edge"): (165, 1.2),
        ("parent", "call_hold"): (174, 1.4), ("parent", "stand"): (180, 1.55), ("agent_a", "seated"): (55, 1.3),
        ("agent_b", "stand"): (28, 0.9), ("agent_c", "stand"): (-35, 1.6), ("deputy", "seated"): (180, 1.4),
        ("mother", "stand"): (180, 1.55)}
# yaw from the front, camera height above the head's centre, radius framed
CLOSE = {"tq": (35, 0.05, 0.17), "front": (0, 0.0, 0.17), "side": (90, 0.03, 0.17), "side2": (-90, 0.03, 0.17),
         "back": (180, 0.05, 0.17), "back34": (215, 0.1, 0.17), "back34b": (145, 0.1, 0.17), "top": (150, 0.45, 0.17),
         "line": (20, 0.02, 0.09), "nape": (180, -0.05, 0.1), "temple": (62, 0.0, 0.085),
         "behind": (180, 0.35, 0.3), "wide": (158, 0.1, 0.32)}


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    cid, pose, looks, out = a[:4]
    shots = a[4:] or ["film", "back"]
    work = os.path.join(os.environ.get("HAIR_WORK", os.path.join(sheet.OUT, "hair", "test")), f"{cid}-{pose}.blend")
    built = os.environ.get("HAIR_BUILT")
    f = os.environ.get("HAIR_FROM") or (work if built else os.path.join(sheet.OUT, f"{cid}-{pose}.blend"))
    bpy.ops.wm.open_mainfile(filepath=f)
    old = os.environ.get("HAIR_OLD")
    if not old and not built:
        t = time.time()
        hair.attach_hair(cid, bpy.data.objects[cid + "_rig"], bpy.data.objects[cid + "_Fitted_body"], "editor", pose,
                         count=int(os.environ.get("HAIR_COUNT", 0)) or None)
        print("GROWN in", round(time.time() - t, 1), "s")
    if looks == "grow":
        os.makedirs(os.path.dirname(work), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=work, copy=True)
        return
    os.makedirs(out, exist_ok=True)
    sheet.studio()
    cy = bpy.context.scene.cycles                       # as the film's stages: denoised with albedo and normal
    cy.use_denoising, cy.denoiser, cy.denoising_input_passes = True, "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL"
    cy.samples = int(os.environ.get("SHEET_SAMPLES", 128))        # fewer and the denoiser smears the strands
    cy.time_limit = float(os.environ.get("HAIR_TIME", 0))  # seconds a picture, 0 for none
    cy.adaptive_threshold = float(os.environ.get("HAIR_NOISE", 0.035))
    n = int(os.environ.get("HAIR_SIZE", 720))
    for look in looks.split(","):
        if look == "stone":
            sheet.stone_look(cid)
        for s in shots:
            c, r = sheet.frame_of(cid, "head")
            if s == "film":
                yaw, h = FILM[(cid, pose)]
                pc, pr = sheet.frame_of(cid, "body")
                cam, d = sheet.camera("cam", yaw, h, pc, pr, (n, n), 50)
                sheet.look_at(cam, c)
                cam.data.lens = 18.0 * (cam.location - c).length / 0.24
            else:
                yaw, dz, r = CLOSE[s]
                cam, d = sheet.camera("cam", yaw, c.z + dz, c, r, (n, n), 85)
            if cid == "teen":
                assert 140 <= yaw % 360 <= 220, "the teen is framed from behind only"
            sheet.lights_for(c, d, 0.6)
            bpy.data.objects["sheet_light_rim"].data.energy *= float(os.environ.get("HAIR_RIM", 2.5))
            p = os.path.join(out, f"{cid}-{pose}-{look}-{s}{'-old' if old else ''}.png")
            bpy.context.scene.render.filepath = p
            t = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDERED", p, round(time.time() - t, 1), "s")


if __name__ == "__main__":
    main()
