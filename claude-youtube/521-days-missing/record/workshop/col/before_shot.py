"""before_shot.py ID: the depth files of a shot's camera are packed and its second renders cleaned before the shot is rendered"""
import json, subprocess, sys, time
from pathlib import Path
R = Path("/home/user/cines-engine/claude-youtube/521-days-missing"); sys.path.insert(0, str(R / "tools"))
e = json.load(open(R / "design/edit/EDL_v2.json")); s = [x for x in e["shots"] if x["id"] == sys.argv[1]][0]["source"]
d = s.get("depth")
if not d or "cam" not in s: sys.exit()
d = R / d; cam = d.name[:-len(".depth.json")]
for i in range(30):                                              # a depth pass that is still being written or packed
    busy = [f for f in (R / "out/stages/.queue").glob("*.run") if d.parent.name in f.name and "depth" in f.read_text()] if i else [f for f in (R / "out/stages/.queue").glob("*.run") if d.parent.name in f.name and "depth" in f.read_text() and cam in f.read_text()]
    busy = [f for f in busy if cam in f.read_text()]
    raw = [f for f in d.parent.glob(f".{cam}*.depth.exr") if f.name.startswith((f".{cam}.depth", f".{cam}.back"))]
    if not busy and not raw: break
    if raw and not busy and time.time() - max(f.stat().st_mtime for f in raw) > 5:
        import dolly
        for f in raw:
            if f.exists(): dolly.depth(f.parent, f.name[1:-len(".depth.exr")])
        break
    time.sleep(6)
if (d.parent / f"{cam}.depth.npz").exists():                       # caged lamps move as one piece
    print(subprocess.run([sys.executable, str(R / "tools/one_piece.py"), f"{d.parent.name}/{cam}"], capture_output=True, text=True).stdout.strip())
if (d.parent / f"{cam}.back.json").exists():
    print(subprocess.run([sys.executable, str(R / "tools/clean_back.py"), f"{d.parent.name}/{cam}"], capture_output=True, text=True).stdout.strip())
