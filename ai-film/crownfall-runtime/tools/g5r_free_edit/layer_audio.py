import numpy as np, subprocess, sys
from scipy.signal import butter, sosfilt
src,dst=sys.argv[1],sys.argv[2]; S2=97
p=subprocess.run(['ffmpeg','-v','error','-i',src,'-vn','-f','f32le','-ac','2','-ar','48000','-'],capture_output=True,check=True)
sr=48000; a=np.frombuffer(p.stdout,np.float32).reshape(-1,2).copy()
cut=int(round(S2/24*sr)); s2=a[cut:].copy()
fade=int(0.05*sr); s2[:fade]*=np.linspace(0,1,fade)[:,None]
out=a.copy(); sos=butter(2,6000,'low',fs=sr,output='sos')
for tau,db in [(8,-5),(18,-8),(34,-11)]:
    d=int(round(tau/24*sr)); layer=sosfilt(sos,s2,axis=0)*10**(db/20)
    n=min(len(layer),len(out)-cut-d); out[cut+d:cut+d+n]+=layer[:n]
pk=np.abs(out).max(); print('peak',round(20*np.log10(pk),2),'dBFS')
if pk>10**(-1/20): out*=10**(-1/20)/pk
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar','48000','-i','-','-c:a','pcm_s24le',dst],input=out.astype(np.float32).tobytes(),check=True)
