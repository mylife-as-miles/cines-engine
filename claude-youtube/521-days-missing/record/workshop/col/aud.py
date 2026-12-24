"""Pictures of sounds: python aud.py OUT.png file[:start:len] ...  (spectrograms side by side, 0..12 kHz log, 1 s each)"""
import sys,subprocess,numpy as np,cv2
from scipy import signal as sg
R=[]
for a in sys.argv[2:]:
    f,s,l=(a.split(":")+["0","1"])[:3] if a.count(":")==2 else (a,"0","1")
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",s,"-t",l,"-i",f,"-ac","1","-ar","48000","-f","f32le","-"],capture_output=True).stdout,np.float32); x=np.pad(x,(0,max(0,int(float(l)*48000)-len(x))))
    F,T,P=sg.spectrogram(x,48000,nperseg=1024,noverlap=768); P=10*np.log10(P+1e-14); P-=P.max(); y=np.geomspace(60,14000,200); G=np.array([np.interp(y,F,P[:,i]) for i in range(P.shape[1])]).T[::-1]
    im=cv2.resize(np.clip((G+70)/70*255,0,255).astype(np.uint8),(300,240)); im=cv2.applyColorMap(im,cv2.COLORMAP_INFERNO); im[:,-3:]=80; R.append(im)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+6]+[np.zeros_like(R[0])]*(6-len(R[i:i+6]))) for i in range(0,len(R),6)]))
