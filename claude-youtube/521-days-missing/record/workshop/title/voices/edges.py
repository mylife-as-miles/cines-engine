import subprocess, numpy as np
from scipy.signal import butter, sosfiltfilt
S="$WORK"
p=subprocess.run(["ffmpeg","-v","error","-i",S+"/footage/in2/e.mp4","-map","0:a:0","-af","aresample=48000:async=1:first_pts=0:resampler=soxr:precision=28,pan=mono|c0=0.5*c0+0.5*c1","-f","f32le","-"],capture_output=True,check=True).stdout
x=np.frombuffer(p,np.float32).astype(np.float64); np.save("e48.npy",x.astype(np.float32)); FS=48000
sos=butter(4,[150,7000],"bp",fs=FS,output="sos")
def show(a,b,step=.02):
    y=sosfiltfilt(sos,x[int((a-1)*FS):int((b+1)*FS)])[FS:-FS]; n=int(step*FS); k=len(y)//n
    e=10*np.log10((y[:k*n].reshape(k,n)**2).mean(1)+1e-12)
    print(f"{a:.2f}:"," ".join(f"{v:.0f}" for v in e))
for a,b in ((70.2,70.9),(73.1,73.9),(100.7,101.4),(105.3,106.1),(190.0,190.8),(196.4,197.4)): show(a,b)
