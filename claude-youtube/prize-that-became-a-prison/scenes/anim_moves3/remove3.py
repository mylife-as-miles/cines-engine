"""Re-solve the move of some shots in an already built stage camera blend, without rebuilding the stage: the blend
holds the captured scene (pruned, dressed, final settings), so only the shots' cameras are replaced.

    flock /tmp/cines_render.lock <bpy python> -I scenes/anim_moves3/remove3.py -- <stage> <camera> --only 02-00[,..]

The plate camera comes from the build record (its 'plate' entry, or for records written before that existed: the
stage camera's loc/aim as a track-to matrix, and its lens, shift and f-number recovered from a shot's crop optics).
Not for the prison exterior: its falling rain is built along the moves (rebuild that stage camera with build3.py).
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build3 as B  # noqa: E402  (sets up the paths)

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import plan as PL  # noqa: E402


def plate_from(rec):
    if "plate" in rec:
        p = rec["plate"]
        return Matrix(p["matrix"]), p
    import common as C
    spec = rec["spec"]
    M0 = C.aim_matrix(spec["loc"], spec["aim"])
    s = rec["shots"][0]
    shot = next(x for x in PL.shots() if x["id"] == s["id"])
    z = s["zoom_mid"]          # lens_k was 1 for every record written before 'plate' existed
    cx, cy = shot["centre_mid"]
    lens0 = s["lens"] / z
    sx0 = s["shift"][0] / z - (cx - 0.5)
    sy0 = s["shift"][1] / z - (0.5 - cy) * B.ASPECT
    return M0, dict(lens=lens0, shift=[sx0, sy0], fstop=s["fstop"] / z, dof=None, focus=spec.get("focus"))


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    stage, camera = a[0], a[1]
    only = a[a.index("--only") + 1].split(",")
    if stage == "prison_exterior":
        raise SystemExit("prison_exterior: its rain follows the moves; rebuild with build3.py")
    t0 = time.time()
    rec_path = os.path.join(B.RECORDS, f"{stage}__{camera}.json")
    rec = json.load(open(rec_path))
    blend = os.path.join(B.PKG, PL.blend_rel(stage, camera))
    bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False, use_scripts=False)
    sc = bpy.context.scene
    M0, plate = plate_from(rec)
    shots = [s for s in PL.combos()[(stage, camera)] if s["id"] in only]
    old_any = bpy.data.objects[f"cam_{shots[0]['id']}"]
    tmp = bpy.data.objects.new("plate_tmp", old_any.data.copy())
    sc.collection.objects.link(tmp)
    d = tmp.data
    d.lens = plate["lens"]
    d.shift_x, d.shift_y = plate["shift"]
    d.dof.aperture_fstop = plate["fstop"]
    if plate.get("dof") is not None:
        d.dof.use_dof = plate["dof"]
    focus_ob = d.dof.focus_object if d.dof.use_dof else None
    focus_pt = focus_ob.matrix_world.translation.copy() if focus_ob is not None else None
    tmp.matrix_world = M0
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    by_id = {r["id"]: i for i, r in enumerate(rec["shots"])}
    was_scene_cam = sc.camera.name if sc.camera else None
    for shot in shots:
        ts = time.time()
        r, mats, optics = B.solve(sc, dg, shot, M0, tmp, stage, focus_pt)
        old = bpy.data.objects.get(f"cam_{shot['id']}")
        if old is not None:
            od = old.data
            bpy.data.objects.remove(old, do_unlink=True)
            if od.users == 0:
                bpy.data.cameras.remove(od)
        ob = B.make_camera(shot["id"], tmp, mats, optics, list(range(1, shot["last"] + 1)))
        rec["shots"][by_id[shot["id"]]] = r
        B.log(f"{shot['id']}: {r['move']} about {r['pivot_how']} {r['pivot_dist']} m, lens {r['lens']} mm, speed "
              f"{r['speed']} %/s (target {r['target']}), travel {r['travel_m']} m, capped {r['capped']}, shrinks "
              f"{r['shrinks']}, fallback {r['fallback']} ({time.time() - ts:.0f} s)")
    td = tmp.data
    bpy.data.objects.remove(tmp, do_unlink=True)
    if td.users == 0:
        bpy.data.cameras.remove(td)
    if was_scene_cam and was_scene_cam in bpy.data.objects:
        sc.camera = bpy.data.objects[was_scene_cam]
    else:
        sc.camera = bpy.data.objects[f"cam_{shots[0]['id']}"]
    table = json.loads(sc["anim3"])
    for shot in shots:
        table[shot["id"]] = dict(cam=f"cam_{shot['id']}", first=1, last=shot["last"], cut=shot["cut"])
    sc["anim3"] = json.dumps(table)
    sc.frame_start, sc.frame_end = 1, max(v["last"] for v in table.values())
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True, relative_remap=False)
    rec["removed"] = time.strftime("%Y-%m-%d %H:%M:%S")
    rec["blend_mb"] = round(os.path.getsize(blend) / 1e6, 2)
    json.dump(rec, open(rec_path, "w"), indent=1)
    B.log(f"re-solved {[s['id'] for s in shots]} in {stage}/{camera} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
