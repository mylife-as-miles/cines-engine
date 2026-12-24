"""Build the stage without rendering (under the machine-wide render lock) and print its diagnostics."""
import fcntl
import os
import sys
import time
import traceback

ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, os.path.join(ROOT, "..", "noir-kit"))
sys.path.insert(0, os.path.join(ROOT, "scenes"))
sys.path.insert(0, os.path.join(ROOT, "scenes", "stages"))
t0 = time.time()
lock = open("/tmp/cines_render.lock", "w")
print("DRY waiting for the lock", flush=True)
fcntl.flock(lock, fcntl.LOCK_EX)
t1 = time.time()
print(f"DRY lock after {t1 - t0:.0f} s", flush=True)
import bpy  # noqa: E402

import setkit as sk  # noqa: E402

sk.reset()
cast = "--nocast" not in sys.argv
try:
    import tim_desk
    tim_desk.build(cast=cast)
    print(f"DRY build ok in {time.time() - t1:.1f} s; objects {len(bpy.data.objects)}", flush=True)
    for extra in sys.argv[1:]:
        if extra.endswith(".py") and "dry_extra" in extra:
            exec(open(extra).read())
except Exception:
    traceback.print_exc()
    print("DRY FAILED", flush=True)
print(f"DRY total {time.time() - t0:.0f} s", flush=True)
