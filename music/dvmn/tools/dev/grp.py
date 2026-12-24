"""grp.py PAGE k0 k1 [scale] out.png : crop staves k0..k1 of a page (whole width of the music)"""
import sys
sys.path.insert(0,'.')
import omr
from PIL import Image
p,k0,k1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); s=float(sys.argv[4]); out=sys.argv[5]
im=omr.load(p); S=omr.staves(im)
y0=int(S[k0][0]-38); y1=int(S[k1][4]+38)
img=Image.open(omr.U+p+'-image.png').convert('L').crop((100,y0,1010,y1))
img.resize((int(img.width*s),int(img.height*s)),Image.LANCZOS).save(out)
