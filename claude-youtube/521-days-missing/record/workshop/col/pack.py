"""Depth files from Blender that lie there for more than 20 s are kept as small files (tools/dolly.py: depth)."""
import sys,time
from pathlib import Path
R=Path("/home/user/cines-engine/claude-youtube/521-days-missing"); sys.path.insert(0,str(R/"tools")); import dolly
for f in sorted((R/"out/stages").glob("*/.*.depth.exr")):
    if time.time()-f.stat().st_mtime<20: continue
    try: a=f.stat().st_size; dolly.depth(f.parent,f.name[1:-len(".depth.exr")]); print(f.parent.name,f.name,round(a/1e6,1),"MB packed",flush=True)
    except Exception as e: print("not packed",f,repr(e)[:160],flush=True)
