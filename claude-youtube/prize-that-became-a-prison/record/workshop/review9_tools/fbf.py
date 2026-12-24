import sys, subprocess, os, glob, shutil
from PIL import Image, ImageDraw, ImageFont
# usage: fbf.py name t0 t1 x y w h cols tile_w [every]
base='$WORK/review9/'
src='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/gfx/graphics_preview_9.mp4'
name=sys.argv[1]; t0=float(sys.argv[2]); t1=float(sys.argv[3])
x,y,w,h=map(int,sys.argv[4:8]); cols=int(sys.argv[8]); tw=int(sys.argv[9])
every=int(sys.argv[10]) if len(sys.argv)>10 else 1
tmp=base+'tmp_'+name; shutil.rmtree(tmp,ignore_errors=True); os.makedirs(tmp)
f0=int(round(t0*24)); f1=int(round(t1*24))
subprocess.run(['ffmpeg','-v','error','-i',src,'-vf',f"select='between(n,{f0},{f1-1})*not(mod(n-{f0},{every}))',crop={w}:{h}:{x}:{y}",'-vsync','0','-q:v','2',tmp+'/c_%04d.jpg'],check=True)
fs=sorted(glob.glob(tmp+'/c_*.jpg'))
th=int(tw*h/w)
rows=(len(fs)+cols-1)//cols
im=Image.new('RGB',(cols*tw,rows*(th+16)),(20,20,20)); d=ImageDraw.Draw(im)
fnt=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
for i,p in enumerate(fs):
    n=f0+i*every
    fr=Image.open(p).resize((tw,th),Image.LANCZOS)
    X=(i%cols)*tw; Y=(i//cols)*(th+16)
    im.paste(fr,(X,Y+16)); d.text((X+3,Y),'%d  %.3fs'%(n,n/24),fill=(255,220,0),font=fnt)
im.save(base+name+'.jpg',quality=90)
print(len(fs))
