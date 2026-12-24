import subprocess, numpy as np
from scipy.signal import butter, sosfiltfilt
S="$WORK"; FS=48000
p=subprocess.run(["ffmpeg","-v","error","-i",S+"/footage/in4/h.mp4","-map","0:a:0","-af","aresample=48000:async=1:first_pts=0:resampler=soxr:precision=28,pan=mono|c0=0.5*c0+0.5*c1","-f","f32le","-"],capture_output=True,check=True).stdout
x=np.frombuffer(p,np.float32).astype(np.float64); sos=butter(4,[150,7000],"bp",fs=FS,output="sos"); y=sosfiltfilt(sos,x)
def show(a,b,step=.02):
    n=int(step*FS); z=y[int(a*FS):int(b*FS)]; k=len(z)//n; e=10*np.log10((z[:k*n].reshape(k,n)**2).mean(1)+1e-12); print(f"{a:.2f}:"," ".join(f"{v:.0f}" for v in e))
for a,b in ((29.3,30.3),(33.0,33.9),(48.9,49.9),(56.4,57.7),(59.5,60.1),(61.3,62.7)): show(a,b)
