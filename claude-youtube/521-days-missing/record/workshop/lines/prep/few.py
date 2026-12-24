# few.py F,F SIZE OUT : frames of v2-07-11 from one start (scratch copy)
import sys; sys.path.insert(0,'gfx3'); import cv2,time; import shots_lines as L; from gl import GL,finish
w,h=map(int,sys.argv[2].split('x')); g=GL(w,h); shot=L.make('v2-07-11',g,128/24)
for n in map(int,sys.argv[1].split(',')): t=time.time(); r=shot(n/24,6); cv2.imwrite(f'{sys.argv[3]}_{n}.png',finish(r['hdr'],n,**r.get('finish',{}))[...,::-1]); print(n,'%.0fs'%(time.time()-t),flush=True)
