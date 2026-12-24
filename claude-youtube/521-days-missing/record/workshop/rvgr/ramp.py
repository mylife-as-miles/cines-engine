import sys,subprocess,numpy as np
SP="$WORK/rvgr"; sys.path.insert(0,SP)
import dev; from PIL import Image
ll=dev.ll
rows=[]
t=np.linspace(0,1,960,dtype=np.float32)[None,:].repeat(60,0)
def ramp(r):
    ll.AMBER_RAMP=r; return ll.amber(t)
rows.append(ramp(ll.AMBER_RAMP))
new=((0.0,(0.0,0.0,0.0)),(0.12,(0.130,0.044,0.010)),(0.35,(0.420,0.158,0.030)),(0.62,(0.780,0.335,0.065)),(0.82,(0.970,0.455,0.095)),(0.93,(1.0,0.530,0.140)),(1.0,(1.0,0.640,0.240)))
rows.append(ramp(new))
# the plain light (1,.3,.03) through AgX at rising strength, as the other stages do it
k=(2.0**np.linspace(-8,4,960)).astype(np.float32)[None,:,None].repeat(60,0)
rows.append(dev.view(k*np.array([1,.3,.03],np.float32),0))
im=np.concatenate(rows,0)
Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(SP+"/r.png")
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",SP+"/r.png","-vf",dev.GRADE.replace("vignette=angle=PI/5.6,","").replace(",noise=alls=4:allf=u",""),SP+"/rg.png"],check=True)
g=np.asarray(Image.open(SP+"/rg.png").convert("RGB"))
for y in (30,90,150): print([tuple(int(v) for v in g[y,x]) for x in (115,336,595,787,893,955)])
