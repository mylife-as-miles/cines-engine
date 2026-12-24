# crop.py PAGE y0 y1 x0 x1 scale out.png  -- crop a page region, upscale (Lanczos), draw faint pitch guides
import sys
from PIL import Image
U='/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/'
p,y0,y1,x0,x1,s,out=sys.argv[1],*map(int,sys.argv[2:6]),float(sys.argv[6]),sys.argv[7]
im=Image.open(U+p+'-image.png').convert('L').crop((x0,y0,x1,y1))
im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
im.save(out)
