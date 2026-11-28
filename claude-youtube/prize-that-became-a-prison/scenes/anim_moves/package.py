"""Pack the camera-move shots for a fresh GPU box: out/gpu_pkg2/moves.list and one tar in out/anim_moves/ with a
SHA-256 manifest inside it and a .sha256 beside it.

    python3 scenes/anim_moves/package.py [--only M1,M5]

The tar unpacks to gpu_pkg2/: the self-contained blends (blend/moves/<id>.blend, textures packed), moves.list, the
runner (run_gpu.sh, render_queue.py), the calibration's render.py, encode.py and check_gpu.py, grade_A.txt (written
from scenes/shoot.py GRADE) and RUN_ON_GPU.md; under source/, the code that built the blends, for the record. The
other agent's beats package unpacks into the same gpu_pkg2/ (blend/beats/, beats.list): run_gpu.sh reads every *.list
in its folder.
"""
import argparse
import hashlib
import io
import os
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.dirname(HERE)
PROD = os.path.dirname(SCENES)
NOIR = os.path.normpath(os.path.join(PROD, "..", "noir-kit"))
TESTS = os.path.join(SCENES, "anim_tests")
OUT = os.path.join(PROD, "out", "anim_moves")
PKG = os.path.join(PROD, "out", "gpu_pkg2")
ROOT = "gpu_pkg2"
NAME = "prize_moves_gpu"
SECONDS = {"M1": 8, "M2": 7, "M3": 5, "M4": 10, "M5": 8, "M6": 10, "M7": 5, "M8": 5}
OPTIONAL = {"M6U": 6}        # packed, but listed commented out: uncomment its line in moves.list to render it
STAGES = ("visiting_room", "home", "void_stage", "prison_exterior", "tim_desk_paper", "tim_desk_mats",
          "hearing_room", "inspection_room_mats")
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("calibration_package", os.path.join(TESTS, "package.py"))
_cal = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cal)
sha, grade_a = _cal.sha, _cal.grade_a          # the calibration packager's helpers


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None)
    a = ap.parse_args()
    ids = a.only.split(",") if a.only else sorted(SECONDS)
    lines = ["# camera-move shots (scenes/anim_moves): id, blend inside the package, first and last frame",
             "# each file is the body of the shot plus a 10-frame handle at each end; the cut uses first+10..last-10"]
    files = []
    for sid in ids + [k for k in OPTIONAL if not a.only]:
        p = os.path.join(OUT, "blend", f"{sid}.blend")
        if not os.path.exists(p):
            raise SystemExit(f"missing {p}: build the shot first (scenes/anim_moves/build.py -- {sid})")
        last = {**SECONDS, **OPTIONAL}[sid] * 24 + 20
        line = f"{sid} blend/moves/{sid}.blend 1 {last}"
        if sid in OPTIONAL:
            line = f"# {line}    <- optional: the crane up for 07-01 (M6's rain cannot play backwards); not approved"
        lines.append(line)
        files.append((f"blend/moves/{sid}.blend", p))
    listing = ("\n".join(lines) + "\n").encode()
    os.makedirs(PKG, exist_ok=True)
    with open(os.path.join(PKG, "moves.list"), "wb") as f:
        f.write(listing)
    files.append(("moves.list", listing))
    for n in ("render_queue.py", "run_gpu.sh", "RUN_ON_GPU.md"):
        files.append((n, os.path.join(HERE, n)))
    for n in ("render.py", "encode.py", "check_gpu.py"):
        files.append((n, os.path.join(TESTS, n)))
    files.append(("grade_A.txt", (grade_a() + "\n").encode()))
    for n in sorted(os.listdir(HERE)):
        if n.endswith((".py", ".md", ".sh")):
            files.append((f"source/scenes/anim_moves/{n}", os.path.join(HERE, n)))
    files.append(("source/scenes/anim_tests/common.py", os.path.join(TESTS, "common.py")))
    for n in ("people.py", "shoot.py", "AGENT_BRIEF.md"):
        files.append((f"source/scenes/{n}", os.path.join(SCENES, n)))
    stage_dir = os.path.join(SCENES, "stages")
    for n in sorted(os.listdir(stage_dir)):
        if n.endswith(".py") and n.startswith(STAGES):
            files.append((f"source/scenes/stages/{n}", os.path.join(stage_dir, n)))
    for n in sorted(os.listdir(NOIR)):
        if n.endswith(".py"):
            files.append((f"source/noir-kit/{n}", os.path.join(NOIR, n)))
    manifest = ("\n".join(f"{sha(src)}  {arc}" for arc, src in files) + "\n").encode()
    tar_path = os.path.join(OUT, NAME + ".tar")
    with tarfile.open(tar_path, "w", format=tarfile.PAX_FORMAT) as tar:
        for arc, src in files + [("MANIFEST.sha256", manifest)]:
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
    print(f"PACKAGE {os.path.join(PKG, 'moves.list')}:\n" + listing.decode())


if __name__ == "__main__":
    main()
