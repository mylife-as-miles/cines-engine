"""Pack the plate shots' camera moves for a fresh GPU box: out/anim_moves3/prize_moves3_gpu.tar (unpacks to gpu_pkg3/)
with a SHA-256 manifest inside and a .sha256 beside it.

    python3 scenes/anim_moves3/package3.py [--gc] [--no-tar]

gpu_pkg3/ holds:
  blend/<stage>/<camera>.blend   one per stage camera, each shot on its own camera cam_<id>; images by relative path
  tex/                           the shared textures, each stored once (content-hash names), used by every blend
  moves3.list                    every shot: <id> <blend> <first> <last>, grouped by blend, the reuse candidates last
  probe.list                     one middle frame per shot, to measure the real per-frame times before the run
  probe_mini.list                one middle frame of one shot per stage (the cheapest probe)
  run_gpu.sh, render_queue3.py   the runner (render and encode only) and its worker; render.py (device selection)
  encode.py, grade_A.txt         grade A and the BT.709 encode;  check_gpu.py, forecast.py, estimate.json
  RUN_ON_GPU.md, SHOTS.md        how to run it; the shot table;  source/  the code that built the blends
--gc deletes textures under out/anim_moves3/pkg/tex that no blend references.
"""
import argparse
import hashlib
import io
import json
import os
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.dirname(HERE)
PROD = os.path.dirname(SCENES)
NOIR = os.path.normpath(os.path.join(PROD, "..", "noir-kit"))
sys.path.insert(0, HERE)
import plan as PL  # noqa: E402

PKG = os.path.join(PL.OUT, "pkg")
ROOT = "gpu_pkg3"
NAME = "prize_moves3_gpu"
# shots whose stage camera already has a rendered package-2 move in the cut (out/gpu_pkg2_results/mp4): listed last
REUSE = {"05-04": "M5", "05-06": "M5", "07-10": "M2", "09-09": "M1", "09-11": "M1", "08-14": "M3", "00-23": "M8",
         "09-14": "M8", "08-16": "M4"}


def sha(path_or_bytes):
    h = hashlib.sha256()
    if isinstance(path_or_bytes, bytes):
        h.update(path_or_bytes)
    else:
        with open(path_or_bytes, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    return h.hexdigest()


def grade_a():
    import ast
    tree = ast.parse(open(os.path.join(SCENES, "shoot.py")).read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "GRADE" for t in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError("GRADE not found in scenes/shoot.py")


def records():
    out = {}
    for (stage, cam), shots in PL.combos().items():
        p = os.path.join(PL.OUT, "moves", f"{stage}__{cam}.json")
        if not os.path.exists(p):
            raise SystemExit(f"missing build record {p}: build {stage}/{cam} first")
        r = json.load(open(p))
        if "textures" not in r:
            raise SystemExit(f"{p} predates texture records: rebuild {stage}/{cam}")
        have = {s["id"] for s in r["shots"]}
        want = {s["id"] for s in shots}
        if have != want:
            raise SystemExit(f"{stage}/{cam}: blend has {sorted(have)}, plan wants {sorted(want)}: rebuild it")
        for s in r["shots"]:
            plan_s = next(x for x in shots if x["id"] == s["id"])
            if s["frames"][1] != plan_s["last"]:
                raise SystemExit(f"{s['id']}: blend has {s['frames'][1]} frames, the EDL now {plan_s['last']}: rebuild")
        out[(stage, cam)] = r
    return out


def drop_order():
    """drop_order.txt: the shots to leave out first if the run must stay under a ceiling (first line dropped first)."""
    p = os.path.join(HERE, "drop_order.txt")
    if not os.path.exists(p):
        return []
    out = []
    for line in open(p):
        out.extend(line.split("#", 1)[0].split())
    return out


def lists(recs):
    order = []
    for (stage, cam), shots in PL.combos().items():
        order.append(((stage, cam), shots))
    reuse = REUSE if PL.selection() is None else {}          # option B: the author chose these shots explicitly
    drops = drop_order()
    main_lines, reuse_lines, probe, mini, seen = [], [], [], [], set()
    drop_lines = {}
    for (stage, cam), shots in order:
        blend = PL.blend_rel(stage, cam)
        for s in shots:
            line = f"{s['id']} {blend} {s['first']} {s['last']}"
            if s["id"] in drops:
                drop_lines[s["id"]] = line
            else:
                (reuse_lines if s["id"] in reuse else main_lines).append(line)
            mid = (s["first"] + s["last"]) // 2
            probe.append(f"{s['id']} {blend} {mid} {mid}")
            if stage not in seen and s["id"] not in reuse:
                seen.add(stage)
                mini.append(f"{s['id']} {blend} {mid} {mid}")
    head = ["# plate shots as real camera moves (scenes/anim_moves3): <id> <blend> <first> <last>",
            f"# each file is the shot plus a {PL.HANDLE}-frame handle at each end; the cut uses first+{PL.HANDLE}.."
            f"last-{PL.HANDLE}", "# grouped by blend (one stage camera per blend) so a worker opens each file once"]
    tail = []
    if reuse_lines:
        tail += ["", "# these stage cameras already have a rendered package-2 move in the cut (out/gpu_pkg2_results/mp4):",
                 "# render them last, or SKIP them to save credits"] + reuse_lines
    if drop_lines:
        tail += ["", "# to stay at or under the credit ceiling these are left for last, the most dispensable at the bottom",
                 "# (SKIP them, or stop the run when the ceiling is reached; see RUN_ON_GPU.md)"]
        tail += [drop_lines[i] for i in reversed(drops) if i in drop_lines]
    moves = "\n".join(head + main_lines + tail) + "\n"
    probe_s = "\n".join(["# one middle frame per shot: measures the real per-frame times (the frames count toward the run)"]
                        + probe) + "\n"
    mini_s = "\n".join(["# one middle frame of one shot per stage: the cheapest look at real times and quality"]
                       + mini) + "\n"
    return moves, probe_s, mini_s


def shots_md(recs, est):
    rows = ["| Id | Stage / camera | Move | Frames | Box s/frame 128 | Credits 128 | Credits 32+OptiX | Note |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    e = {r["id"]: r for r in est.get("shots", [])} if est else {}
    for (stage, cam), shots in PL.combos().items():
        r = recs[(stage, cam)]
        by = {s["id"]: s for s in r["shots"]}
        for s in shots:
            m = by[s["id"]]
            x = e.get(s["id"], {})
            rows.append(f"| {s['id']} | {stage}/{cam} | {describe(m)} | {m['frames'][1]} | "
                        f"{x.get('box_s_per_frame_128', '')} | {x.get('credits_128', '')} | {x.get('credits_32', '')} | "
                        f"{note(dict(m, why=s.get('why') or m.get('why', ''), safe=s.get('safe') or m.get('safe')))} |")
    return "\n".join(rows) + "\n"


def describe(m):
    mv = m["move"]
    parts = []
    if mv.get("yaw"):
        parts.append(f"arc {mv['yaw']:+.1f} deg")
    if mv.get("pitch"):
        parts.append(f"crane arc {mv['pitch']:+.1f} deg")
    if mv.get("dolly"):
        parts.append(f"dolly {mv['dolly'] * m['pivot_dist']:+.2f} m")
    if mv.get("truck"):
        parts.append(f"truck {mv['truck']:+.2f} m")
    if mv.get("tilt"):
        parts.append(f"tilt {mv['tilt']:+.1f} deg")
    if mv.get("ped"):
        parts.append(f"pedestal {mv['ped']:+.2f} m")
    return (", ".join(parts) or "hold") + f" about {m['pivot_how']} at {m['pivot_dist']:.1f} m ({m['lens']:.0f} mm, " \
        f"{m['speed']:.1f} %/s)"


def note(m):
    n = []
    if m.get("fallback"):
        n.append(f"fallback: {m['fallback']}")
    if m.get("safe"):
        n.append("safe move")
    if m.get("shrinks"):
        n.append(f"shrunk {m['shrinks']}x by the edge check")
    if m["id"] in REUSE and PL.selection() is None:
        n.append(f"package-2 {REUSE[m['id']]} covers this camera")
    if m.get("why"):
        n.append(m["why"])
    return "; ".join(n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gc", action="store_true")
    ap.add_argument("--no-tar", action="store_true")
    a = ap.parse_args()
    recs = records()
    tex = sorted({t for r in recs.values() for t in r["textures"]})
    tex_dir = os.path.join(PKG, "tex")
    missing = [t for t in tex if not os.path.exists(os.path.join(tex_dir, t))]
    if missing:
        raise SystemExit(f"textures missing from {tex_dir}: {missing[:5]}")
    extra = sorted(set(f for f in os.listdir(tex_dir) if not f.endswith(".part")) - set(tex))
    if extra and a.gc:
        for f in extra:
            os.remove(os.path.join(tex_dir, f))
        print(f"PACKAGE removed {len(extra)} unreferenced textures")
    est_path = os.path.join(PL.OUT, "estimate.json")
    est = json.load(open(est_path)) if os.path.exists(est_path) else None
    moves, probe, mini = lists(recs)
    for n, b in (("moves3.list", moves), ("probe.list", probe), ("probe_mini.list", mini),
                 ("SHOTS.md", shots_md(recs, est))):
        with open(os.path.join(PKG, n), "w") as f:
            f.write(b)
    files = []
    for (stage, cam), r in recs.items():
        rel = PL.blend_rel(stage, cam)
        files.append((rel, os.path.join(PKG, rel)))
    for t in tex:
        files.append((f"tex/{t}", os.path.join(tex_dir, t)))
    for n in ("moves3.list", "probe.list", "probe_mini.list", "SHOTS.md"):
        files.append((n, os.path.join(PKG, n)))
    if est is not None:
        files.append(("estimate.json", est_path))
    for n in ("run_gpu.sh", "render_queue3.py", "forecast.py", "RUN_ON_GPU.md"):
        files.append((n, os.path.join(HERE, n)))
    for n in ("render.py", "encode.py", "check_gpu.py"):
        files.append((n, os.path.join(SCENES, "anim_tests", n)))
    files.append(("grade_A.txt", (grade_a() + "\n").encode()))
    for n in sorted(os.listdir(HERE)):
        if n.endswith((".py", ".md", ".sh", ".json", ".txt")):
            files.append((f"source/scenes/anim_moves3/{n}", os.path.join(HERE, n)))
    for n in ("moves.py", "rain.py"):
        files.append((f"source/scenes/anim_moves/{n}", os.path.join(SCENES, "anim_moves", n)))
    files.append(("source/scenes/anim_tests/common.py", os.path.join(SCENES, "anim_tests", "common.py")))
    files.append(("source/scenes/shoot.py", os.path.join(SCENES, "shoot.py")))
    for (stage, cam), r in recs.items():
        files.append((f"source/moves/{stage}__{cam}.json", os.path.join(PL.OUT, "moves", f"{stage}__{cam}.json")))
    manifest = ("\n".join(f"{sha(src)}  {arc}" for arc, src in files) + "\n").encode()
    with open(os.path.join(PKG, "MANIFEST.sha256"), "wb") as f:
        f.write(manifest)
    size = sum(len(src) if isinstance(src, bytes) else os.path.getsize(src) for _, src in files)
    blend_mb = sum(os.path.getsize(os.path.join(PKG, PL.blend_rel(s, c))) for (s, c) in recs) / 1e6
    tex_mb = sum(os.path.getsize(os.path.join(tex_dir, t)) for t in tex) / 1e6
    print(f"PACKAGE {len(recs)} blends {blend_mb:.0f} MB, {len(tex)} textures {tex_mb:.0f} MB "
          f"({len(extra)} unreferenced {'removed' if a.gc else 'left out'}), {len(files) + 1} files, {size / 1e6:.0f} MB")
    if a.no_tar:
        return
    tar_path = os.path.join(PL.OUT, NAME + ".tar")
    with tarfile.open(tar_path + ".part", "w", format=tarfile.PAX_FORMAT) as tar:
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
    os.replace(tar_path + ".part", tar_path)
    digest = sha(tar_path)
    with open(tar_path + ".sha256", "w") as f:
        f.write(f"{digest}  {os.path.basename(tar_path)}\n")
    print(f"PACKAGE {tar_path}: {os.path.getsize(tar_path) / 1e6:.1f} MB, sha256 {digest}")


if __name__ == "__main__":
    main()
