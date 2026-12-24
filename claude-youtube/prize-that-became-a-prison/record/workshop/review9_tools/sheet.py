import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
# usage: sheet.py out.jpg cols width f1 f2 ...
out=sys.argv[1]; cols=int(sys.argv[2]); w=int(sys.argv[3]); files=sys.argv[4:]
h=int(w*9/16)
rows=(len(files)+cols-1)//cols
S=Image.new('RGB',(cols*w,rows*(h+18)),(40,40,40))
d=ImageDraw.Draw(S)
try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
except: font=ImageFont.load_default()
for i,f in enumerate(files):
    im=Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS)
    x=(i%cols)*w; y=(i//cols)*(h+18)
    S.paste(im,(x,y+18))
    n=os.path.basename(f).split('.')[0]
    num=int(''.join(c for c in n if c.isdigit()))
    d.text((x+3,y+1),f"{n} t={num/24:.2f}",fill=(255,255,0),font=font)
S.save(out,quality=88)
