# the true last frame of v2-07-10, made by the edit's own code (tools/dolly.py, scenes/shoot.py's GRADE)
import sys,json,subprocess,time; sys.path.insert(0,'tools'); import numpy as np, assemble as A
from pathlib import Path
t0=time.time(); e={s['id']:s for s in json.loads(Path('design/edit/EDL_v2.json').read_text())['shots']}['v2-07-10']; src=e['source']; n=e['frames']; print(n,{k:v for k,v in src.items() if k!='move'},src.get('move'))
import dolly; d=Path(A.ROOT/src['depth']); cam=d.name.removesuffix('.depth.json'); z,meta=dolly.load(d.parent,cam); one=dolly.Dolly(A.read_rgb(src['image']),z,meta,src['cam'],back=dolly.back(d.parent,cam,z)); f=one.frame(1.); print(f.shape,'%.0fs'%(time.time()-t0))
f=np.ascontiguousarray(f[...,:3]); h,w=f.shape[:2]; o=sys.argv[1]
subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-','-vf',A.grade_filter(),'-frames:v','1',o],input=f.tobytes(),check=True); print(o)
