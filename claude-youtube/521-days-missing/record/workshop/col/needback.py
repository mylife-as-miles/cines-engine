"""needback.py: which cameras of the film uncover a wide strip but have no second render for it"""
import json, os, re, subprocess, sys
from pathlib import Path
os.chdir("/home/user/cines-engine/claude-youtube/521-days-missing"); M = json.load(open("design/edit/moves.json")); E = json.load(open("design/edit/EDL_v2.json"))["shots"]; seen = {}
for s in E:
    im = (s["source"].get("image") or ""); m = re.match(r"out/stages/([^/]+)/(?:color_|final_)?(.+)\.png", im)
    if not m or not s["source"].get("cam"): continue
    st, cam = m[1], m[2]; k = f"{st}/{cam}"; d = Path(f"out/stages/{st}/{cam}.depth.json")
    if not d.exists():                                              # a light state of a camera
        c = next((x for x in sorted((q.name[:-11] for q in Path(f"out/stages/{st}").glob("*.depth.json")), key=len, reverse=True) if cam.startswith(x)), None)
        if not c: seen.setdefault(k, ["no depth yet", s["id"]]); continue
        k = f"{st}/{c}"; cam = c
    seen.setdefault(k, ["", ""])[1] += s["id"] + " "
for k, v in seen.items():
    st, cam = k.split("/")
    if v[0]: print(k, v); continue
    b = Path(f"out/stages/{st}/{cam}.back.json")
    if b.exists(): print(k, "has", len(json.load(open(b))["strips"]), v[1]); continue
    mv = M.get(k)
    if not mv or mv.get("cam") is False: print(k, "no move", v[1]); continue
    r = subprocess.run([sys.executable, "tools/dolly.py", "strips", f"out/stages/{st}", cam, json.dumps(mv)], capture_output=True, text=True)
    l = next((x for x in r.stdout.splitlines() if x.startswith("STRIPS ")), "FAIL " + r.stderr[-200:]); print(k, l, v[1], flush=True)
