import sys
from PIL import Image,ImageDraw,ImageFont
# sheet.py out.jpg cols width label=path ...
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
it=[a.split('=',1) for a in sys.argv[4:]]
ims=[]
for l,p in it:
    im=Image.open(p); im.draft('RGB',(w,w*9//16)); im=im.convert('RGB'); h=round(im.height*w/im.width)
    im=im.resize((w,h),Image.LANCZOS); ims.append((l,im))
h=max(i.height for _,i in ims); bar=22
rows=(len(ims)+cols-1)//cols
S=Image.new('RGB',(cols*w+(cols-1)*4,rows*(h+bar)),(40,40,40)); d=ImageDraw.Draw(S)
f=ImageFont.load_default(16)
for k,(l,im) in enumerate(ims):
    x=(k%cols)*(w+4); y=(k//cols)*(h+bar); S.paste(im,(x,y+bar)); d.text((x+4,y+2),l,fill=(255,255,255),font=f)
S.save(out,quality=92)
print(S.size)
