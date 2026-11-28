"""Build one real-camera-move shot (M1-M8, scenes/anim_moves/shots.py) into a self-contained .blend.

    flock /tmp/cines_render.lock <bpy python> -I scenes/anim_moves/build.py -- M5 [stage|move|all] [--out PATH]

  stage  build the stage, run its per-camera hook, prune what it hides, add the shot's dressing, save
         out/anim_moves/cache/<id>_stage.blend (slow: the stage and its cast)
  move   open that cache, bake the camera move, set the final render settings, print the predicted speed, save
         out/anim_moves/blend/<id>.blend with every image packed (fast)
  all    both, in one process (the default; what the package is built with)
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moves as MV  # noqa: E402

import bpy  # noqa: E402

import common as C  # noqa: E402
import shots  # noqa: E402


def stage_step(sid, shot):
    mod, spec = MV.build_stage(shot["stage"], shot["cam"], cast=shot.get("cast", False), env=shot.get("env"))
    if shot.get("extras"):
        shot["extras"](mod, spec)
    MV.prune_hidden(keep=("anim_cam",))
    MV.remove_dark_lights()
    MV.stage_settings(mod, spec, noise_threshold=shot.get("noise_threshold"))
    sc = bpy.context.scene
    sc["move_shot"] = sid
    sc["move_spec"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in spec.items()
                       if isinstance(v, (int, float, str, tuple, list))}
    path = os.path.join(MV.CACHE, f"{sid}_stage.blend")
    MV.save_cache(path)
    return path


def move_step(sid, shot, out):
    clock = MV.Clock(shot["seconds"])
    sc = bpy.context.scene
    spec = dict(sc["move_spec"].to_dict()) if hasattr(sc["move_spec"], "to_dict") else dict(sc["move_spec"])
    mv = shot["move"](clock, spec)
    cam = MV.animate_camera(clock, mv["locs"], mv["aims"], mv["lens"], mv["fstop"], mv["focus"],
                            rolls=mv.get("rolls"))
    MV.describe_path(clock, mv["locs"], mv["aims"], mv["lens"])
    MV.final_settings(clock, samples=shot.get("samples", 128))
    keep = shot["keep"]() if shot.get("keep") else None
    pct = MV.predict_speed(clock, cam, keep=keep, label=sid)
    sc["move_predicted_pct_s"] = round(pct, 3)
    sc["move_seconds"] = shot["seconds"]
    sc["move_fingerprint"] = C.fingerprint([cam], frames=(clock.f0, (clock.f0 + clock.f1) // 2, clock.f1))
    MV.log(f"{sid}: frames {clock.f0}-{clock.f1}, cut {clock.cut0}-{clock.cut1}, fingerprint "
           f"{sc['move_fingerprint']}")
    C.save(os.path.abspath(out))


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    sid = a[0]
    step = a[1] if len(a) > 1 and not a[1].startswith("--") else "all"
    out = a[a.index("--out") + 1] if "--out" in a else os.path.join(MV.BLENDS, f"{sid}.blend")
    shot = shots.SHOTS[sid]
    t0 = time.time()
    cache = os.path.join(MV.CACHE, f"{shot.get('cache_from', sid)}_stage.blend")
    if step in ("stage", "all") and not shot.get("cache_from"):
        cache = stage_step(sid, shot)
    if step in ("move", "all"):
        for k, v in (shot.get("env") or {}).items():
            os.environ[k] = v
        MV.open_cache(cache)
        move_step(sid, shot, out)
    MV.log(f"{sid} {step} done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
