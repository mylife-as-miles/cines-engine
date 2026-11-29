"""One contact sheet per stage: a row per shot; columns: the plate as the edit cropped it (the reference), then the
real move's first, middle and last frame (the file's extremes, handles included) from check3.py. Each row is
labelled with the shot, the move and its predicted speed. Internal check sheets only (never in the film).

    python3 scenes/anim_moves3/sheets.py [--stage void_stage] [--grade]
"""
import argparse
import glob
import json
import os
import subprocess

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(PROD, "out", "anim_moves3")
CHECK = os.path.join(OUT, "check")
W, H = 480, 270
LAB = 30


def plate_crop(stage, camera, zoom, centre):
    im = Image.open(os.path.join(PROD, "frames", "raw", stage, f"{camera}.png")).convert("RGB")
    iw, ih = im.size
    cw, ch = iw / zoom, ih / zoom
    cx, cy = centre[0] * iw, centre[1] * ih
    x0 = min(max(0, cx - cw / 2), iw - cw)
    y0 = min(max(0, cy - ch / 2), ih - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)


def grade(path):
    """Grade A on a check frame (scenes/shoot.py GRADE, no grain), for judging as the film will look."""
    import ast
    tree = ast.parse(open(os.path.join(PROD, "scenes", "shoot.py")).read())
    g = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
             and any(getattr(t, "id", None) == "GRADE" for t in n.targets))
    g = g.split(",noise=")[0]
    out = path.replace(".png", ".g.jpg")
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(path):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf", g, "-q:v", "3", out], check=True)
    return out


def describe(r):
    mv = r["move"]
    parts = []
    if mv.get("yaw"):
        parts.append(f"arc {mv['yaw']:+.1f} deg")
    if mv.get("pitch"):
        parts.append(f"crane {mv['pitch']:+.1f} deg")
    if mv.get("dolly"):
        parts.append(f"dolly {mv['dolly'] * r['pivot_dist']:+.2f} m")
    if mv.get("truck"):
        parts.append(f"truck {mv['truck']:+.2f} m")
    if mv.get("tilt"):
        parts.append(f"tilt {mv['tilt']:+.1f} deg")
    if mv.get("ped"):
        parts.append(f"ped {mv['ped']:+.2f} m")
    s = ", ".join(parts) or "hold"
    extra = []
    if r.get("fallback"):
        extra.append(f"FALLBACK {r['fallback']}")
    if r.get("shrinks"):
        extra.append(f"shrunk x{r['shrinks']}")
    if r.get("capped"):
        extra.append("capped " + "/".join(r["capped"]))
    return (f"{r['id']}  {r['stage']}/{r['camera']}  {r['body']}+12 fr  edl {r['edl_move']}  ->  {s} about "
            f"{r['pivot_how']} @ {r['pivot_dist']:.1f} m, {r['lens']:.0f} mm, {r['speed']:.1f} %/s  "
            f"{' '.join(extra)}")


def sheet(stage, do_grade):
    recs = []
    for p in sorted(glob.glob(os.path.join(OUT, "moves", f"{stage}__*.json"))):
        recs.extend(json.load(open(p))["shots"])
    if not recs:
        return None
    order = {}
    import sys
    sys.path.insert(0, HERE)
    import plan
    for i, s in enumerate(plan.shots()):
        order[s["id"]] = (i, s)
    recs = [r for r in recs if r["id"] in order]
    if not recs:
        return None
    recs.sort(key=lambda r: order[r["id"]][0])
    cols = 4
    img = Image.new("RGB", (cols * W + (cols - 1) * 4, len(recs) * (H + LAB + 6)), (24, 24, 24))
    d = ImageDraw.Draw(img)
    for row, r in enumerate(recs):
        y = row * (H + LAB + 6)
        s = order[r["id"]][1]
        d.text((4, y + 2), describe(r), fill=(255, 220, 90))
        d.text((4, y + 15), f"voice: {s['voice'][:150]}", fill=(170, 170, 170))
        try:
            tiles = [plate_crop(r["stage"], r["camera"], s["zoom_mid"], s["centre_mid"])]
        except FileNotFoundError:
            tiles = [Image.new("RGB", (W, H), (60, 0, 0))]
        f0, f1 = r["frames"]
        fm = (f0 + f1) // 2
        for f in (f0, fm, f1):
            p = os.path.join(CHECK, "frames", f"{r['id']}_{f:04d}.png")
            if os.path.exists(p):
                tiles.append(Image.open(grade(p) if do_grade else p).convert("RGB").resize((W, H)))
            else:
                tiles.append(Image.new("RGB", (W, H), (80, 0, 0)))
        for c, t in enumerate(tiles):
            img.paste(t, (c * (W + 4), y + LAB))
        for c, lab in enumerate(("edit crop of plate", f"first f{f0}", f"middle f{fm}", f"last f{f1}")):
            d.text((c * (W + 4) + 4, y + LAB + 2), lab, fill=(120, 200, 255))
    os.makedirs(os.path.join(CHECK), exist_ok=True)
    path = os.path.join(CHECK, f"sheet_{stage}.jpg")
    img.save(path, quality=85)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default=None)
    ap.add_argument("--grade", action="store_true")
    a = ap.parse_args()
    stages = [a.stage] if a.stage else sorted({os.path.basename(p).split("__")[0]
                                               for p in glob.glob(os.path.join(OUT, "moves", "*.json"))})
    for st in stages:
        p = sheet(st, a.grade)
        if p:
            print(f"SHEET {p}")


if __name__ == "__main__":
    main()
