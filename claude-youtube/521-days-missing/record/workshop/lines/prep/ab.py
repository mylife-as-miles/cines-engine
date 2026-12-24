# ab.py T,T SIZE : the same frames with two patterns of the time offset, from one start
import sys,os; os.environ.setdefault('MOD','1'); sys.path.insert(0,'gfx3'); import numpy as np,cv2,time
from pathlib import Path
import shots_lines as L, gl as G
from gl import GL,finish
w,h=map(int,sys.argv[2].split('x')); out=sys.argv[3]; f=Path('gfx3/shaders/lines_rooms.glsl'); src=f.read_text()
old="float ign(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031+mom*.0713); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z)-.5; }"
new="float ign(vec2 p){ return fract(52.9829189*fract(dot(floor(p)+5.588238*mom,vec2(.06711056,.00583715))))-.5; }"
assert old in src or new in src
F=[round(float(x)*24) for x in sys.argv[1].split(',')]
for k,s in (('hash',src.replace(new,old)),('fine',src.replace(old,new))):
    f.write_text(s); t0=time.time(); g=GL(w,h); shot=L.make('v2-07-11',g,128/24); print(k,'ready %.0fs'%(time.time()-t0),flush=True)
    for n in F: t1=time.time(); r=shot(n/24,6); im=finish(r['hdr'],n,**r.get('finish',{})); cv2.imwrite(f'{out}_{k}_{n}.png',im[...,::-1]); print(k,n,'%.0fs'%(time.time()-t1),flush=True)
f.write_text(src)
