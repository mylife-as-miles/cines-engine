import sys
from PIL import Image,ImageDraw,ImageFont
# crop.py out scale cols  label=path:x,y,w,h ...
out,sc,cols=sys.argv[1],float(sys.argv[2]),int(sys.argv[3])
ims=[]
g=1.0
args=sys.argv[4:]
if args and args[0].startswith('gain='): g=float(args.pop(0)[5:])
for a in args:
    l,r=a.split('=',1); p,b=r.rsplit(':',1); x,y,w,h=map(int,b.split(','))
    im=Image.open(p).convert('RGB').crop((x,y,x+w,y+h)).resize((round(w*sc),round(h*sc)),Image.LANCZOS)
    if g!=1: im=im.point(lambda v:min(255,int(255*((v/255)**(1/g)))))
    ims.append((l,im))
W=max(i.width for _,i in ims);H=max(i.height for _,i in ims);rows=(len(ims)+cols-1)//cols
S=Image.new('RGB',(cols*W+(cols-1)*4,rows*(H+20)),(60,60,60));d=ImageDraw.Draw(S);f=ImageFont.load_default(15)
for k,(l,im) in enumerate(ims):
    x=(k%cols)*(W+4);y=(k//cols)*(H+20);S.paste(im,(x,y+20));d.text((x+4,y+1),l,fill=(255,255,255),font=f)
S.save(out,quality=94);print(S.size)
