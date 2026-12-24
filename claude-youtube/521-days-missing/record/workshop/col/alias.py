"""alias.py: pictures that share a camera share its depth: the depth files of one are given to the other when they are newer"""
import json, os, shutil
from pathlib import Path
R = Path("/home/user/cines-engine/claude-youtube/521-days-missing/out/stages"); M = R.parents[1] / "design/edit/moves.json"
SAME = {"girl_room/wide_night_off": "girl_room/wide_night", "basement_room/call_lit": "basement_room/call", "lantern/close_alone": "lantern/close", "house_exterior/window_amber1_dark": "house_exterior/window_amber1",
        "night_table/clock": "night_table/clock_944", "basement_room/phone_low_lit": "basement_room/phone_low", "house_exterior/wide_amber1": "house_exterior/wide_amber0"}
def big(f, like, to):          # at the size of the first second render
    import subprocess
    subprocess.run(["$WORK/gfxenv/bin/python", "-c", "import cv2,sys; a=cv2.imread(sys.argv[1]); b=cv2.imread(sys.argv[2]); cv2.imwrite(sys.argv[3], a if a.shape==b.shape else cv2.resize(a,b.shape[1::-1],interpolation=cv2.INTER_LANCZOS4))", str(f), str(like), str(to)], check=True)
def state(a, c0, c1):          # a picture that is another light state of the same camera: its own second renders (cam.backN_state.png) where they exist
    if c1.startswith(c0 + "_"):
        for f in a.parent.glob(c0 + ".back[0-9]" + c1[len(c0):] + ".png"): big(f, a.parent / (c0 + f.name[len(c0):len(c0) + 6] + ".png"), a.parent / (c1 + f.name[len(c0):len(c0) + 6] + ".png"))
for new, old in SAME.items():
    a, b = R / (old + ".depth.json"), R / (new + ".depth.json"); az, bz = R / (old + ".depth.npz"), R / (new + ".depth.npz")
    ab, bb = R / (old + ".back.json"), R / (new + ".back.json"); c0, c1 = old.split("/")[1], new.split("/")[1]
    if ab.exists() and b.exists() and (not bb.exists() or bb.stat().st_mtime < ab.stat().st_mtime):          # second renders that came later than the depth
        n = [x.get("n", i) for i, x in enumerate(json.loads(ab.read_text())["strips"])]
        if all((a.parent / f"{c0}.back{i}.depth.npz").exists() and (a.parent / f"{c0}.back{i}.png").exists() for i in n):
            for f in sorted(a.parent.glob(c0 + ".back*"), key=lambda f: f.suffix == ".json"): shutil.copyfile(f, b.parent / (c1 + f.name[len(c0):]))
            state(a, c0, c1); os.utime(bb, (ab.stat().st_mtime,) * 2); print("ALIAS second renders", new, "<-", old, flush=True)
    if not (a.exists() and az.exists()) or (b.exists() and bz.exists() and bz.stat().st_mtime >= az.stat().st_mtime): continue
    j = json.loads(a.read_text()); j["camera"] = new.split("/")[1]; b.write_text(json.dumps(j, indent=1)); shutil.copyfile(az, bz); os.utime(bz, (az.stat().st_mtime,) * 2)
    c0, c1 = old.split("/")[1], new.split("/")[1]
    for f in a.parent.glob(c0 + ".back*"): shutil.copyfile(f, b.parent / (c1 + f.name[len(c0):]))
    state(a, c0, c1); print("ALIAS", new, "<-", old, flush=True)
