"""Look at single light layers without Blender: lay.py <npz> <out.png> name[:gain] ..."""
import sys, subprocess, numpy as np
z=np.load(sys.argv[1]); ims=[]
for q in sys.argv[3:]:
    n,_,g=q.partition(":"); a=z[n].astype(np.float32)*float(g or 1); ims.append(np.clip(a/(a+.18)*1.18,0,1)**(1/2.2)); print(n,"mean %.4f p99 %.4f max %.3f"%(z[n].mean(),np.percentile(z[n],99),z[n].max()))
while len(ims)%3: ims.append(np.zeros_like(ims[0]))
g=np.concatenate([np.concatenate(ims[i:i+3],1) for i in range(0,len(ims),3)],0); h,w=g.shape[:2]
subprocess.run(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-i","-",sys.argv[2]],input=(g*255).astype(np.uint8).tobytes(),check=True)
