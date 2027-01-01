"""Everything that is finished, in one video: 0.01 to 1.05 as it stands in the film, then the finished shots of later chapters on the same unbroken music."""
import sys, os, json, subprocess, copy
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/edit'); os.chdir(R)
import numpy as np, film as F, mix as X, cut as C
SR,FPS=X.SR,F.FPS; T=R+'/out/film/merge_'
cut=C.load('edit/cut.json'); S=cut['shots']; idx={s['id']:k for k,s in enumerate(S)}
first=[k for k,s in enumerate(S) if s['end']<=S[idx['1.05c']]['end']]; later=[idx[i] for i in '2.06a 2.10a 3.08c 3.22a 4.00a 4.06a 4.14a 4.20a'.split()]
bad={S[k]['id']:w for k in first+later for w in [F.waits(S[k])] if w}
if bad: print('waits',bad); sys.exit(4)
files,notes=F.segments(cut,first+later,(1920,1080)); print(notes)
n1=sum(S[k]['frames'] for k in first); n2=sum(S[k]['frames'] for k in later); a1,a2=n1*SR//FPS,n2*SR//FPS
w,told=X.whole(cut); print({k:v for k,v in told.items() if k!='key'}); g=X.O.db2(told['gain_db'])
one=X.O.ff_read(w,ch=2)[:a1].copy()
bed=np.zeros((a2+SR,2),np.float32)
for p in ('music','tune','rooms'):
    x=X.O.ff_read('out/score/stems_voice/'+p+'.wav',ch=2); x=x[a1:a1+a2+SR]
    bed[:len(x)]+=x*(X.O.db2(-6) if p=='rooms' else 1)
rows={r['id']:r for r in cut['rows']}; take=[]; t=0.
for k in later:
    s=S[k]; r=rows[s['row']]
    if r.get('file') and s['id'] not in('3.08c','4.00a'):
        r=copy.deepcopy(r); off=r['t']-s['start']/FPS; L=r['said']-r['t']
        if s['id']=='3.22a':
            y=X.O.ff_read(r['file']); y=y.mean(1) if y.ndim>1 else y; h=SR//100; e=np.sqrt((y[:len(y)//h*h].reshape(-1,h)**2).mean(1)); q=e<e.max()*.02
            runs=[]; i=0
            while i<len(q):
                j=i
                while j<len(q) and q[j]: j+=1
                if j-i>=15: runs.append((i/100,j/100))
                i=max(j,i+1)
            end=min(runs,key=lambda z:abs((z[0]+z[1])/2-(s['frames']/FPS-off))); print('pauses in 3.22',runs,'cut in',end); m=int((end[0]+.08)*SR); z=y[:m].copy(); z[-480:]*=np.linspace(1,0,480)
            f=T+'322.wav'; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s24le',f],input=z.astype(np.float32).tobytes(),check=True); r['file']=f; L=m/SR
        r['t']=t+max(off,0); r['said']=r['t']+L; take.append(r)
    t+=s['frames']/FPS
c2=dict(cut,rows=take); P0=X.P; X.P=lambda *q:(q[0] if q[0].startswith('/') else P0(*q)); v=X.narrator(c2,a2,print)
e=np.zeros(a2); 
for r in take: e[max(0,int((r['t']-.25)*SR)):int((r['said']+.35)*SR)]=1
w_=int(.5*SR); c=np.cumsum(np.r_[np.zeros(w_//2),e,np.zeros(w_-w_//2)]); d=(c[w_:]-c[:-w_])[:a2]/w_
two=(bed[:a2]*X.O.db2(-3.5*d)[:,None].astype(np.float32)+v[:,None])*g
x=np.concatenate([one,two]); h=int(.12*SR)                         # the same music goes on: a short crossing hides the change of the rooms
pre=X.O.ff_read(w,ch=2)[a1:a1+h]; r_=np.linspace(0,1,h,dtype=np.float32)[:,None]; x[a1:a1+h]=pre*(1-r_)*0+x[a1:a1+h]
f_=int(1.3*SR); x[-f_:]*=(np.cos(np.linspace(0,np.pi,f_))*.5+.5).astype(np.float32)[:,None]
raw=T+'s.f32'; x.astype(np.float32).tofile(raw); wav=T+'s.wav'; lim=.79
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',raw,'-af',f'aresample=192000,alimiter=limit={lim}:attack=3:release=60:level=false:asc=true:latency=true,aresample={SR}','-c:a','pcm_s24le',wav],check=True)
print('all',X.O.measure_file(wav)); print('part two rms',20*np.log10(np.sqrt((two**2).mean())),'one',20*np.log10(np.sqrt((one**2).mean())),'music at join before/after',[round(float(20*np.log10(np.sqrt((x[a1+int(q*SR):a1+int((q+.2)*SR)]**2).mean())+1e-9)),1) for q in (-.6,-.4,-.2,0,.2,.4)])
out=R+'/out/film/merged.mp4'; F.join(files,wav,out); print(out,F.frames_in(out),n1+n2); F.phone(out,out[:-4]+'_phone.mp4')
json.dump([[S[k]['id'],S[k]['frames']] for k in first+later],open(T+'order.json','w'))
