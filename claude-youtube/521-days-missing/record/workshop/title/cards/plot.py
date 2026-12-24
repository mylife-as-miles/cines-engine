"""spectrum + loudness of each recording with the word starts drawn in"""
import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/tools')
import voice_words as V
C=json.load(open(sys.argv[1]))["passages"]; out=sys.argv[2]; ids=sys.argv[3:] or list(C)
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",15)
rows=[]
PX=170                                                # px a second
for i in ids:
    x,sr=V.recording(i); n=512; hop=sr//PX
    fr=np.stack([x[k:k+n]*np.hanning(n) for k in range(0,len(x)-n,hop)]); sp=20*np.log10(np.abs(np.fft.rfft(fr,axis=1))[:,:150]+1e-4)
    im=np.clip((sp.T[::-1]+45)/75,0,1); im=(im*255).astype(np.uint8); im=np.repeat(im,1,axis=0)
    W=1900; can=Image.new("RGB",(W,240),(0,0,0)); can.paste(Image.fromarray(im).convert("RGB"),(0,30))
    d=ImageDraw.Draw(can); db=V.loudness(x,sr)
    top=np.percentile(db,97)
    pts=[(k*PX/100,235-max(0,(v-(top-40)))*1.2) for k,v in enumerate(db)]; d.line(pts,fill=(90,220,120),width=1)
    y=235-(40-21)*1.2; d.line([(0,y),(W,y)],fill=(120,60,60))
    for j,(w,s,e) in enumerate(C[i]["words"]):
        d.line([(s*PX,24),(s*PX,180)],fill=(255,190,60)); d.text((s*PX+1,2 if j%2 else 14),w,font=F,fill=(255,255,255))
    d.text((W-90,215),i,font=F,fill=(255,255,255)); rows.append(np.array(can))
Image.fromarray(np.vstack(rows)).save(out)
