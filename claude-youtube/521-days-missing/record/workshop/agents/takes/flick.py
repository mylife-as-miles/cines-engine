"""flick.py ID ... : change from frame to frame of finished shots, measured on 192x108 grey.
Prints for each shot: median change, and every frame whose change is far above its neighbours (a jump), and the 12x9 block that changed most."""
import sys,subprocess,numpy as np,os
for i in sys.argv[1:]:
    f="out/film/shots/%s.mp4"%i
    if not os.path.exists(f): print(i,"no file"); continue
    r=subprocess.run(["ffmpeg","-v","error","-threads","1","-i",f,"-vf","scale=192:108:flags=area,format=gray","-f","rawvideo","-"],capture_output=True).stdout
    a=np.frombuffer(r,np.uint8).reshape(-1,108,192).astype(np.float32)
    n=len(a); d=np.abs(np.diff(a,axis=0)); m=d.mean((1,2))
    b=np.abs(np.diff(a,axis=0).reshape(n-1,9,12,12,16).mean((2,4)))   # blocks 12 high? -> 9 rows x 12 cols
    bm=b.reshape(n-1,-1).max(1); med=np.median(m); out=[]
    for t in range(n-1):
        lo,hi=max(0,t-4),min(n-1,t+5); nb=np.median(np.delete(m[lo:hi],t-lo)); nbb=np.median(np.delete(bm[lo:hi],t-lo))
        if (m[t]>2.2*nb+0.25) or (bm[t]>3*nbb+2.5):
            k=b[t].argmax(); out.append("f%d d%.2f/%.2f blk%.1f@(%d,%d)"%(t+1,m[t],nb,bm[t],(k%12)*160+80,(k//12)*120+60))
    print("%s n%d mean %.1f..%.1f med %.2f %s"%(i,n,a.mean((1,2)).min(),a.mean((1,2)).max(),med,"JUMPS "+"; ".join(out[:14]) if out else "smooth"))
