import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/tools')
import voice_words as V
C=json.load(open(sys.argv[1]))["passages"]; F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",16)
PX=400; W=1900
def strip(i):
    x,sr=V.recording(i); n=384; T=len(x)/sr; w=int(T*PX)+1
    x=np.concatenate([np.zeros(n//2),x,np.zeros(n)])
    fr=np.stack([x[int(k*sr/PX):int(k*sr/PX)+n]*np.hanning(n) for k in range(w)]); sp=20*np.log10(np.abs(np.fft.rfft(fr,axis=1))[:,:130]+1e-4)
    im=(np.clip((sp.T[::-1]+42)/68,0,1)*255).astype(np.uint8)
    can=Image.new("RGB",(w,190),(0,0,0)); can.paste(Image.fromarray(im).convert("RGB"),(0,40)); d=ImageDraw.Draw(can)
    for j,(q,s,e) in enumerate(C[i]["words"]):
        d.line([(s*PX,36),(s*PX,172)],fill=(255,190,60)); d.text((s*PX+2,2 if j%2 else 18),q,font=F,fill=(255,255,255))
    for k in range(int(T*10)+1):
        d.line([(k*40,172),(k*40,190 if k%5==0 else 178)],fill=(120,160,220))
        if k%5==0: d.text((k*40+3,174),f"{k/10:.1f}",font=F,fill=(120,160,220))
    return np.array(can)
rows=[]
for i in sys.argv[3:] or list(C):
    a=strip(i)
    for k in range(0,a.shape[1],W-100):
        r=np.zeros((190,W,3),np.uint8); c=a[:,k:k+W]; r[:,:c.shape[1]]=c; rows.append(r)
        if k+W>=a.shape[1]: break
Image.fromarray(np.vstack(rows)).save(sys.argv[2]); print(len(rows))
