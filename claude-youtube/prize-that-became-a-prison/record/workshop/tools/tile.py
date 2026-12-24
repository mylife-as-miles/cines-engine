import sys
from PIL import Image, ImageDraw
# usage: tile.py out.jpg cols x0,y0,x1,y1 scale frames...
out=sys.argv[1]; cols=int(sys.argv[2]); box=tuple(int(v) for v in sys.argv[3].split(',')); sc=float(sys.argv[4]); frames=[int(f) for f in sys.argv[5:]]
D='$WORK/rev5/all/f_%04d.jpg'
ims=[]
for f in frames:
    im=Image.open(D%(f+1)).crop(box)
    im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
    d=ImageDraw.Draw(im); d.rectangle((0,0,110,18),fill=(0,0,0)); d.text((3,3),'%d %.2fs'%(f,f/24),fill=(255,255,0))
    ims.append(im)
w,h=ims[0].size; rows=(len(ims)+cols-1)//cols
S=Image.new('RGB',(w*cols+2*(cols-1),h*rows+2*(rows-1)),(255,0,255))
for i,im in enumerate(ims): S.paste(im,((i%cols)*(w+2),(i//cols)*(h+2)))
S.save(out,quality=92); print(S.size)
