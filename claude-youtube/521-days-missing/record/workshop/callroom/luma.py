import sys,subprocess,numpy as np
for p in sys.argv[1:]:
    w,h=map(int,subprocess.run(["ffprobe","-v","error","-show_entries","stream=width,height","-of","csv=p=0",p],capture_output=True,text=True).stdout.strip().split(","))
    x=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout,np.uint8).reshape(h,w,3).astype(float)
    l=x@[.2126,.7152,.0722]; print(p.split("/")[-1],"mean %.1f p50 %.0f p90 %.0f p99 %.0f max %.0f"%(l.mean(),np.percentile(l,50),np.percentile(l,90),np.percentile(l,99),l.max()))
