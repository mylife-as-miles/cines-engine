import subprocess,sys
for p in sys.argv[1:]:
    raw=subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-vf","scale=480:270","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    v=sorted(.2126*raw[i]+.7152*raw[i+1]+.0722*raw[i+2] for i in range(0,len(raw),3)); n=len(v)
    print(p.split("/")[-1],"mean %.0f median %.0f p90 %.0f p99 %.0f"%(sum(v)/n,v[n//2],v[int(n*.9)],v[int(n*.99)]))
