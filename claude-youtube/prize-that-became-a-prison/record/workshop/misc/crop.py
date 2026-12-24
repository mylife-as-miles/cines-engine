import sys
from PIL import Image, ImageOps
D='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/graded/leather_market/'
n,x0,y0,x1,y1,s,out=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7]
im=Image.open(D+n).crop((x0,y0,x1,y1))
if len(sys.argv)>8: im=ImageOps.autocontrast(im.convert('RGB'),cutoff=0.5)
im.resize(((x1-x0)*s,(y1-y0)*s),Image.LANCZOS).save(out)
