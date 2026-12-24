"""qp.py <npz> <out.png> <gains> ...: as qd.py, with the quilt's own pool of lamp light"""
import sys,subprocess,os,numpy as np
SP=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SP); import dev; ll=dev.ll
src=open("/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/girl_room_quilt.py").read(); ns={"np":np}; exec(src[src.index("def pool("):src.index("def build():")],ns); pool=lambda L:ns["pool"](L,**eval(os.environ.get("POOL","dict()")))
L=pool({k:v.astype(np.float32) for k,v in np.load(sys.argv[1]).items()})
for out,js in zip(sys.argv[2::2],sys.argv[3::2]):
    ll.develop(L,eval(js),-1.5,out); gr=out.replace(".png","_graded.png")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",out,"-vf",dev.GRADE,gr],check=True)
    raw=subprocess.run(["ffmpeg","-loglevel","error","-i",gr,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(-1,3).astype(float); l=a@[.2126,.7152,.0722]
    print(os.path.basename(out),"GRADED mean %.1f median %.0f p90 %.0f p99 %.0f"%(l.mean(),np.median(l),np.percentile(l,90),np.percentile(l,99)))
