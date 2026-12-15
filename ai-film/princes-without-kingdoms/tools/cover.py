#!/usr/bin/env python3
"""The cover: the four princes in four tall panels, the title across them. Made locally from the film's own frames.
    python3 tools/cover.py out.png W H  then panels as path:cx:cy:zoom (cx, cy = face centre as fractions)"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
out,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); panels=sys.argv[4:]
F='/home/user/cines-engine/ai-film/crownfall-runtime/out/fonts/CormorantGaramond-wght.ttf'
canvas=Image.new('RGB',(W,H),(8,8,9)); n=len(panels); gap=max(4,W//400); pw=(W-gap*(n-1))//n
for i,p in enumerate(panels):
    path,cx,cy,z=p.split(':'); cx,cy,z=float(cx),float(cy),float(z)
    im=Image.open(path).convert('RGB'); iw,ih=im.size
    ch=ih/z; cw=ch*pw/H
    if cw>iw: cw=iw; ch=cw*H/pw
    x0=min(max(0,cx*iw-cw/2),iw-cw); y0=min(max(0,cy*ih-ch/2),ih-ch)
    crop=im.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((pw,H),Image.LANCZOS)
    crop=ImageEnhance.Brightness(crop).enhance(0.92)
    canvas.paste(crop,(i*(pw+gap),0))
# darken the lower third for the title
g=Image.new('L',(1,H)); 
for y in range(H): g.putpixel((0,y),int(max(0,min(235,(y-H*0.52)/(H*0.42)*235))))
canvas=Image.composite(Image.new('RGB',(W,H),(6,6,7)),canvas,g.resize((W,H)))
d=ImageDraw.Draw(canvas)
def font(sz,wght):
    f=ImageFont.truetype(F,sz)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f
def centre(text,y,f,fill,track=0):
    w=sum(d.textlength(c,font=f) for c in text)+track*(len(text)-1); x=(W-w)/2
    for c in text: d.text((x,y),c,font=f,fill=fill); x+=d.textlength(c,font=f)+track
t1=font(int(H*0.15),600); t2=font(int(H*0.045),500); t3=font(int(H*0.032),400)
centre('CROWNFALL',H*0.62,t1,(236,226,206),track=int(H*0.012))
centre('PRINCES WITHOUT KINGDOMS',H*0.80,t2,(214,196,160),track=int(H*0.010))
centre('a film by Osita Miles',H*0.89,t3,(190,182,170),track=int(H*0.002))
canvas.save(out,quality=95); print('wrote',out,canvas.size)
