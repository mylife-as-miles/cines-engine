"""qd.py <npz> <out.png> <python dict of gains>: develop and grade the quilt's layers without Blender"""
import sys,subprocess,os,numpy as np
SP=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SP); import dev; ll=dev.ll
L={k:v.astype(np.float32) for k,v in np.load(sys.argv[1]).items()}
for out,js in zip(sys.argv[2::2],sys.argv[3::2]):
    ll.develop(L,eval(js),-1.5,out); gr=out.replace(".png","_graded.png")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",out,"-vf",dev.GRADE,gr],check=True)
    raw=subprocess.run(["ffmpeg","-loglevel","error","-i",gr,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    l=np.frombuffer(raw,np.uint8).reshape(-1,3).astype(float)@[.2126,.7152,.0722]
    print(os.path.basename(out),"GRADED mean %.1f median %.0f p90 %.0f p99 %.0f"%(l.mean(),np.median(l),np.percentile(l,90),np.percentile(l,99)))
