"""Pack the animated key beats for the GPU box: out/gpu_pkg2/beats.list and one tar in out/anim_beats/ with a SHA-256
manifest inside it and a .sha256 beside it.

    python3 scenes/anim_beats/package.py [--only B1,B5a]

The tar unpacks into gpu_pkg2/, beside the camera-move package (scenes/anim_moves/package.py, which brings the runner:
run_gpu.sh, render_queue.py, the calibration's render.py, encode.py, check_gpu.py and grade_A.txt). It holds:
  blend/beats/<file>.blend   the self-contained beat files (textures packed, no caches)
  beats.list                 one line per beat: <id> <blend path> <first frame> <last frame> (render_queue.py's format)
  RUN_BEATS.md               the beats, their frames, what to check
  MANIFEST_beats.sha256      the SHA-256 of every file of this tar (named so it does not replace the moves manifest)
  source/scenes/anim_beats/, source/scenes/anim_tests/, source/scenes/ab_hk/  the code that built them, for the record
The calibration shots B1-B3 and the Hong Kong walk B4 are the files already built and checked (out/anim_tests/blend,
out/ab_hk/blend), copied in under their beat ids.
"""
import argparse
import io
import os
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.dirname(HERE)
PROD = os.path.dirname(SCENES)
OUT = os.path.join(PROD, "out", "anim_beats")
PKG = os.path.join(PROD, "out", "gpu_pkg2")
ROOT = "gpu_pkg2"
NAME = "prize_beats_gpu"
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("calibration_package", os.path.join(SCENES, "anim_tests", "package.py"))
_cal = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cal)
sha = _cal.sha

# id, source blend, packaged name, first, last, what it is. The order is the render order (priority first).
BEATS = [   # id, source blend, packaged name, first, last, listed (False: in the tar, commented out in the list), what
    ("B1", "out/anim_tests/blend/A_typing.blend", "B1_typing", 1, 116, True, "the hand typing the reply"),
    ("B6", "out/anim_beats/blend/B6_tote.blend", "B6_tote", 1, 128, True, "the officer lifting the tote"),
    ("B7", "out/anim_beats/blend/B7_door.blend", "B7_door", 1, 128, True, "the cell door closing"),
    ("B4", "out/ab_hk/blend/AB_HK.blend", "B4_hk_rain", 11, 106, True,
     "Dawn walking in the Hong Kong rain (the cut range only: the dearest frames)"),
    ("B5a", "out/anim_beats/blend/B5_overhead.blend", "B5a_belt_overhead", 1, 140, True, "the bags on the belt, overhead"),
    ("B5b", "out/anim_beats/blend/B5_curtain.blend", "B5b_belt_curtain", 1, 128, True,
     "the bags out through the strip curtain"),
    ("B2", "out/anim_tests/blend/B_walk.blend", "B2_walk", 1, 116, True, "the walk to the check-in scale"),
    ("B3", "out/anim_tests/blend/C_corridor.blend", "B3_corridor", 11, 106, True,
     "dust in the corridor light (the cut range only: the dearest frames)"),
    ("B5c", "out/anim_beats/blend/B5_belt.blend", "B5c_belt_tunnel", 1, 128, False,
     "the bags away down the tunnel: dropped to fit the budget, remove the # to render it"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None, help="comma-separated beat ids")
    a = ap.parse_args()
    keep = set(a.only.split(",")) if a.only else None
    lines = ["# animated key beats (scenes/anim_beats): id, blend inside the package, first and last frame",
             "# each file holds the beat's body plus a 10-frame handle at each end (the cut uses its frames 11..N-10);",
             "# B3 and B4, the dearest per frame, are listed for their cut range only",
             "# in priority order: drop from the bottom if the budget must come down"]
    files = []
    for bid, src, name, first, last, listed, what in BEATS:
        if keep and bid not in keep:
            continue
        p = os.path.join(PROD, src)
        if not os.path.exists(p):
            raise SystemExit(f"missing {p}: build the beat first")
        lines.append(f"{'' if listed else '# '}{bid} blend/beats/{name}.blend {first} {last}    # {what}")
        files.append((f"blend/beats/{name}.blend", p))
    listing = ("\n".join(lines) + "\n").encode()
    os.makedirs(PKG, exist_ok=True)
    with open(os.path.join(PKG, "beats.list"), "wb") as f:
        f.write(listing)
    files.append(("beats.list", listing))
    files.append(("RUN_BEATS.md", os.path.join(HERE, "RUN_BEATS.md")))
    for sub in ("anim_beats", "anim_tests", "ab_hk"):
        d = os.path.join(SCENES, sub)
        for n in sorted(os.listdir(d)):
            if n.endswith((".py", ".md", ".sh")):
                files.append((f"source/scenes/{sub}/{n}", os.path.join(d, n)))
    manifest = ("\n".join(f"{sha(src)}  {arc}" for arc, src in files) + "\n").encode()
    os.makedirs(OUT, exist_ok=True)
    tar_path = os.path.join(OUT, NAME + ".tar")
    with tarfile.open(tar_path, "w", format=tarfile.PAX_FORMAT) as tar:
        for arc, src in files + [("MANIFEST_beats.sha256", manifest)]:
            arcname = f"{ROOT}/{arc}"
            if isinstance(src, bytes):
                info = tarfile.TarInfo(arcname)
                info.size, info.mtime, info.mode = len(src), int(time.time()), 0o644
                tar.addfile(info, io.BytesIO(src))
            else:
                info = tar.gettarinfo(src, arcname)
                info.uid = info.gid = 0
                info.uname = info.gname = "root"
                info.mode = 0o755 if arc.endswith(".sh") else 0o644
                with open(src, "rb") as f:
                    tar.addfile(info, f)
    digest = sha(tar_path)
    with open(tar_path + ".sha256", "w") as f:
        f.write(f"{digest}  {os.path.basename(tar_path)}\n")
    print(f"PACKAGE {tar_path}: {os.path.getsize(tar_path) / 1e6:.1f} MB, {len(files) + 1} files, sha256 {digest}")
    print(f"PACKAGE {os.path.join(PKG, 'beats.list')}:\n" + listing.decode())


if __name__ == "__main__":
    main()
