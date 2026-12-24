import subprocess, sys, numpy as np
# cutat.py CLIP A B REGION(x0,y0,x1,y1) : how different neighbouring frames are inside the region, per source frame
clip,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fps=30000/1001
raw=subprocess.run(["ffmpeg","-v","error","-ss",f"{(a-.5)/fps:.6f}","-i",clip,"-frames:v",str(b-a+1),"-an","-fps_mode","passthrough","-vf","scale=480:270:flags=area,format=gray","-f","rawvideo","-"],capture_output=True).stdout
v=np.frombuffer(raw,np.uint8).reshape(-1,270,480).astype(np.float32)
x0,y0,x1,y1=[int(float(t)) for t in sys.argv[4].split(",")]
v=v[:,y0:y1,x0:x1]
for i in range(1,len(v)): print(a+i, f"{(a+i)/fps:.3f}", f"{np.abs(v[i]-v[i-1]).mean():6.2f}", f"mean {v[i].mean():5.1f}")
