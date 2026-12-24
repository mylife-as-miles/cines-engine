"""qdepth.py PRIO STAGE CAM FOLDER 'move JSON' : a depth picture for a camera whose finished picture lies in out/stages/FOLDER; the move is stored under both names"""
import json, os, subprocess, sys, time
from pathlib import Path
S = "$WORK"; R = Path("/home/user/cines-engine/claude-youtube/521-days-missing"); os.chdir(R)
prio, stage, cam, folder, move = sys.argv[1:6]
if move != "-": subprocess.run(["python3", S + "/col/setmove.py", *[x for k in dict.fromkeys((f"{folder}/{cam}", f"{stage}/{cam}")) for x in (k, move)]], check=True, stdout=subprocess.DEVNULL)
d = dict(stage=stage, cam=cam, out=f"out/stages/{folder}/{cam}.depth.json", opts=["--moves", "design/edit/moves.json"] + ([] if folder == stage else ["--out", f"out/stages/{folder}"]) + sys.argv[6:],
         env={"GFXPY": S + "/gfxenv/bin/python"}, tool="scenes/depth.py")
p = R / f"out/stages/.queue/{int(prio):02d}_{time.time_ns() // 1000}_{stage}_depth.wait"; p.write_text(json.dumps(d)); print("queued", p.name, d["out"])
