# the last frame of v2-07-10 and the one that would follow it, by the edit's own code of today
import sys,json,subprocess,time; sys.path.insert(0,'tools'); import numpy as np, assemble as A, dolly
from pathlib import Path
e={s['id']:s for s in json.loads(Path('design/edit/EDL_v2.json').read_text())['shots']}['v2-07-10']; src=e['source']; n=e['frames']; t0=time.time(); mv=json.loads(Path('design/edit/moves.json').read_text())['v2-07-10']; print('move in the EDL',src['cam'],'in moves.json',mv,'overlay' if e.get('layers') else 'no layers',e.get('fx'),flush=True)
d=Path(A.ROOT/src['depth']); cam=d.name.removesuffix('.depth.json'); z,meta=dolly.load(d.parent,cam); one=dolly.Dolly(A.read_rgb(src['image']),z,meta,src['cam'],back=dolly.back(d.parent,cam,z,src['cam']))
for u,o in ((1.,'end10.png'),(1+1/(n-1),'next10.png')):
    f=np.ascontiguousarray(one.frame(u)[...,:3]); h,w=f.shape[:2]; subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-','-vf',A.grade_filter(),'-frames:v','1',sys.argv[1]+o],input=f.tobytes(),check=True); print(o,f.shape,'%.0fs'%(time.time()-t0),flush=True)
print(A.grade_filter())
