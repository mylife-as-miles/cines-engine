import sys; sys.path.insert(0,sys.path[0])
from lib import *
import cv2, os
W=os.path.dirname(os.path.abspath(__file__))
def spec(x, a, b, name, fmax=8000, nwin=1024, hop=None, width=1500, H=520, lo=-105, hi=-25, tick=0.1, wave=True):
    """spectrogram + waveform (log level) of x[a:b] seconds"""
    seg=x[int(max(a,0)*FS):int(b*FS)]
    hop = hop or max(1,int(len(seg)/width))
    pad=np.pad(seg,(nwin//2,nwin//2))
    n=(len(pad)-nwin)//hop+1
    w=np.hanning(nwin)
    idx=np.arange(nwin)[None,:]+hop*np.arange(n)[:,None]
    F=np.fft.rfft(pad[idx]*w,4096,axis=1)
    P=20*np.log10(np.abs(F)/(w.sum()/2)+1e-9)
    k=int(fmax/(FS/4096))
    im=P[:,:k].T[::-1]
    im=np.clip((im-lo)/(hi-lo),0,1)
    im=(im*255).astype(np.uint8)
    im=cv2.resize(im,(width,H),interpolation=cv2.INTER_AREA)
    im=cv2.applyColorMap(im,cv2.COLORMAP_INFERNO)
    # waveform
    wv=np.zeros((180,width,3),np.uint8)
    e=np.linspace(0,len(seg),width+1).astype(int)
    for c in range(width):
        s=seg[e[c]:max(e[c+1],e[c]+1)]
        t,bm=s.max(),s.min()
        wv[int(90-np.clip(t*2.2,-1,1)*88):int(90-np.clip(bm*2.2,-1,1)*88)+1,c]=(230,230,230)
    out=np.vstack([im,wv])
    t=np.ceil(a/tick)*tick
    while t<b:
        px=int((t-a)/(b-a)*width)
        cv2.line(out,(px,H-6),(px,H+180),(90,160,90),1)
        cv2.putText(out,f'{t:.2f}',(px+3,H+172),cv2.FONT_HERSHEY_SIMPLEX,0.42,(120,255,120),1,cv2.LINE_AA)
        t+=tick
    for f in range(1000,int(fmax),1000):
        y=int(H-f/fmax*H); cv2.line(out,(0,y),(8,y),(255,255,255),1); cv2.putText(out,f'{f//1000}k',(10,y+4),cv2.FONT_HERSHEY_SIMPLEX,0.4,(255,255,255),1,cv2.LINE_AA)
    cv2.imwrite(name,out,[cv2.IMWRITE_JPEG_QUALITY,88])
if __name__=='__main__':
    b=load(f'{W}/b.wav').mean(1)
    spec(b,26.85,27.85,f'{W}/s_b_mother.jpg',fmax=6000,nwin=512,tick=0.05)
