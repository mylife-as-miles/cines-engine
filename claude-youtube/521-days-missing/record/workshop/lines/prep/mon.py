# mon.py T,T OUT [gain] : stills of the monitor picture, and the same laid on the monitor by the edit's own tools with the film's grade
import sys,json,subprocess,time; P='/home/user/cines-engine/claude-youtube/521-days-missing'; sys.path[:0]=['gfx3',P+'/tools']
import numpy as np, cv2, shots_monitor as M, composite as C, assemble as A; from gl import GL,finish
T=[float(x) for x in sys.argv[1].split(',')]; out=sys.argv[2]; gain=float(sys.argv[3]) if len(sys.argv)>3 else 1.
t0=time.time(); g=GL(960,540); shot=M.make('v2-06-01p',g,134/24); print('ready %.1fs'%(time.time()-t0),flush=True); F=[]
for t in T: n=round(t*24); r=shot(n/24,4); F.append(finish(r['hdr'],n,**r['finish']))
print('drawn %.1fs'%(time.time()-t0)); np.save(out+'.npy',np.array(F))
class Tex:
    w,h=960,540
    def get(s,k): return F[k].astype(np.float32)/255.
B=P+'/out/stages/gamer_room/'; plate=cv2.imread(B+'color_screen_blank.png')[...,::-1]; pins=C.load_pins(B+'color_screen.corners.json',plate.shape[1],plate.shape[0]); K=C.Composite(plate,pins,'screen',tex=Tex(),tex_gain=gain,glow=dict(sigma_px=60,gain=.35)); D=[]
for k in range(len(T)):
    a=np.ascontiguousarray(K.frame(k,np.eye(2,3))); q=subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-i','-','-vf',A.grade_filter(),'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],input=a.tobytes(),capture_output=True,check=True).stdout; D.append(np.frombuffer(q,np.uint8).reshape(1080,1920,3))
cv2.imwrite(out+'_close.png',np.vstack([np.hstack([D[i][60:500,150:920] for i in (0,2)]),np.hstack([D[i][60:500,150:920] for i in (3,5)])])[...,::-1]) if len(D)>5 else None
lab=lambda a,t: cv2.putText(a.copy(),'%.2f s'%t,(12,26),0,.7,(255,255,255),2,cv2.LINE_AA)
rows=lambda L: np.vstack([np.hstack(L[i:i+2]) for i in range(0,len(L),2)]); cv2.imwrite(out+'.png',rows([lab(f,t) for f,t in zip(F,T)])[...,::-1]); cv2.imwrite(out+'_room.png',rows([lab(cv2.resize(d,(960,540),interpolation=cv2.INTER_AREA),t) for d,t in zip(D,T)])[...,::-1])
print('mean',[round(float(f.mean()),1) for f in F],'luma',[round(float((f@np.array([.2126,.7152,.0722])).mean()),1) for f in F],'p99',[int(np.percentile(f.max(-1),99)) for f in F])
