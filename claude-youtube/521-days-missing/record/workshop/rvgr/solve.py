"""solve.py: which scene-linear light (before exposure -1.5) gives a wanted graded colour? brute force on the AgX LUT and the grade's curves + saturation (no vignette)"""
import sys,re,numpy as np
SP="$WORK"; sys.path.insert(0,SP+"/rvgr"); import dev, subprocess
N=dev.N; ax=2.0**np.linspace(-12,7,N); lut=dev.LUT.reshape(-1,3)
g=lut.astype(np.float32); h=g.shape[0]; w=343; H=-(-h//w); im=np.zeros((H*w,3),np.uint8); im[:h]=np.clip(np.round(g*255),0,255)
gr=dev.GRADE.split(",format=rgb24")[0]
raw=subprocess.run(["ffmpeg","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{H}","-i","-","-vf",gr+",format=rgb24","-f","rawvideo","-pix_fmt","rgb24","-"],input=im.tobytes(),capture_output=True,check=True).stdout
G=np.frombuffer(raw,np.uint8).reshape(-1,3)[:h].astype(float)
def solve(c):
    d=((G-np.array(c,float))**2@[.5,1.0,.35]); i=np.argsort(d)[:12]; k=1/(d[i]+.5); idx=np.array(np.unravel_index(i,(N,N,N))).T
    e=(idx*k[:,None]).sum(0)/k.sum(); lin=2.0**(e/(N-1)*19-12)*2**1.5; return tuple(round(float(v),4) for v in lin), G[i[0]].astype(int).tolist()
if __name__=="__main__":
    for c in eval("["+sys.argv[1]+"]"): print(c,"luma %.0f"%(np.array(c)@[.2126,.7152,.0722]),"-> linear",*solve(c))
