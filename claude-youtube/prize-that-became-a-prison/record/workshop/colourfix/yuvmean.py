import sys, subprocess, numpy as np
f=sys.argv[1]; w=h=64
d=subprocess.run(["ffmpeg","-v","error","-i",f,"-frames:v","1","-f","rawvideo","-pix_fmt","yuv420p","-"],capture_output=True).stdout
y=np.frombuffer(d[:w*h],np.uint8); u=np.frombuffer(d[w*h:w*h+w*h//4],np.uint8); v=np.frombuffer(d[w*h+w*h//4:],np.uint8)
print(f, "Y U V", y.mean(), u.mean(), v.mean())
