import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont
video, out = sys.argv[1], sys.argv[2]
times = [float(x) for x in sys.argv[3].split(',')]
cols = int(sys.argv[4]) if len(sys.argv)>4 else 4
W=384
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
ims=[]
tmpd=os.path.join(os.path.dirname(out),'gridtmp'); os.makedirs(tmpd,exist_ok=True)
for i,t in enumerate(times):
    p=f'{tmpd}/f{i}.jpg'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',video,'-frames:v','1','-vf',f'scale={W}:-2',p],check=True)
    im=Image.open(p).convert('RGB'); d=ImageDraw.Draw(im)
    m=int(t//60); s=t-60*m
    d.rectangle([0,0,90,22],fill=(0,0,0)); d.text((3,1),f'{m}:{s:04.1f}',font=font,fill=(255,220,0))
    ims.append(im)
h=ims[0].height; rows=(len(ims)+cols-1)//cols
G=Image.new('RGB',(W*cols,h*rows))
for i,im in enumerate(ims): G.paste(im,((i%cols)*W,(i//cols)*h))
G.save(out,quality=85)
