"""Build and check every stage camera of the plan, one Blender process at a time under the render lock.

    python3 scenes/anim_moves3/build_all.py [--stage void_stage] [--camera bags] [--force] [--no-check]
                                            [--check-only] [--spp 12]

Resumable: a stage camera whose blend and check timing exist (and are newer than plan.py / overrides.json) is
skipped unless --force. Logs: out/anim_moves3/logs/{build,check}_<stage>__<camera>.log.
"""
import argparse
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan as PL  # noqa: E402

BPY = os.environ.get("BPY", "/tmp/claude-0/-home-user-cines-engine/73593c7c-6dfc-5879-82bf-97979958b8ab/scratchpad/"
                            "bpyenv/bin/python")
LOCK = "/tmp/cines_render.lock"


def run(cmd, log):
    t0 = time.time()
    with open(log, "w") as f:
        r = subprocess.run(["flock", LOCK, BPY, "-I", *cmd], stdout=f, stderr=subprocess.STDOUT, cwd=PL.PROD)
    return r.returncode, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage")
    ap.add_argument("--camera")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-check", action="store_true")
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--spp", default="12")
    a = ap.parse_args()
    logs = os.path.join(PL.OUT, "logs")
    os.makedirs(logs, exist_ok=True)
    os.makedirs(os.path.join(PL.OUT, "tmp"), exist_ok=True)
    stamp = max(os.path.getmtime(os.path.join(HERE, n)) for n in ("plan.py", "build3.py", "overrides.json")
                if os.path.exists(os.path.join(HERE, n)))
    todo = [(s, c) for (s, c) in PL.combos() if (not a.stage or s == a.stage) and (not a.camera or c == a.camera)]
    print(f"ALL {len(todo)} stage cameras", flush=True)
    for stage, cam in todo:
        tag = f"{stage}__{cam}"
        blend = os.path.join(PL.OUT, "pkg", PL.blend_rel(stage, cam))
        rec = os.path.join(PL.OUT, "moves", f"{tag}.json")
        timing = os.path.join(PL.OUT, "check", "timing", f"{tag}.json")
        fresh = os.path.exists(blend) and os.path.exists(rec) and os.path.getmtime(rec) > stamp
        if not a.check_only and (a.force or not fresh):
            code, dt = run([os.path.join(HERE, "build3.py"), "--", stage, cam], os.path.join(logs, f"build_{tag}.log"))
            print(f"ALL build {tag}: exit {code} in {dt:.0f} s", flush=True)
            if code != 0:
                continue
        if a.no_check:
            continue
        if a.force or a.check_only or not os.path.exists(timing) or os.path.getmtime(timing) < os.path.getmtime(blend):
            code, dt = run([os.path.join(HERE, "check3.py"), "--", blend, "--spp", a.spp],
                           os.path.join(logs, f"check_{tag}.log"))
            print(f"ALL check {tag}: exit {code} in {dt:.0f} s", flush=True)
        st = os.statvfs(PL.PROD)
        free = st.f_bavail * st.f_frsize / 1e9
        print(f"ALL disk free {free:.2f} GB", flush=True)
        if free < 1.6:
            print("ALL stopping: disk below 1.6 GB free", flush=True)
            break


if __name__ == "__main__":
    main()
