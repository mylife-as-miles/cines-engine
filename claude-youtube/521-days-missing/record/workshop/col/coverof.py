"""coverof.py STAGE CAM: the base zoom the camera tool picks for a move, in %"""
import json, sys, os, cv2, numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; os.chdir(R); sys.path.insert(0,R+"tools"); import dolly
st,cam=sys.argv[1:3]; mv=json.load(open("design/edit/moves.json"))[f"{st}/{cam}"]; d=R+"out/stages/"+st
from pathlib import Path
z,meta=dolly.load(Path(d),cam); a=cv2.cvtColor(cv2.imread(f"{d}/color_{cam}.png"),cv2.COLOR_BGR2RGB)
o=dolly.Dolly(a,z,meta,mv); print(cam, mv, "zoom", round((o.zoom-1)*100,2))
