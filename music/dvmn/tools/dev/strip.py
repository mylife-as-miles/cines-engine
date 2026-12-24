"""strip.py k scale out.png [pages...] : stack staff k of each page (with bar numbers)"""
import sys
sys.path.insert(0,'.')
import omr
from PIL import Image, ImageDraw
k=int(sys.argv[1]); s=float(sys.argv[2]); out=sys.argv[3]
sel=sys.argv[4:]
rows=[]
for line in open('pages.txt'):
    p,b0=line.split()
    if sel and p not in sel and b0 not in sel: continue
    im=omr.load(p); S=omr.staves(im)
    y0=int(S[k][0]-22); y1=int(S[k][4]+22)
    img=Image.open(omr.U+p+'-image.png').convert('L').crop((60,y0,1010,y1))
    d=ImageDraw.Draw(img); d.text((2,2),b0,fill=0)
    rows.append(img)
W=max(r.width for r in rows); H=sum(r.height for r in rows)
M=Image.new('L',(W,H),255); y=0
for r in rows: M.paste(r,(0,y)); y+=r.height
M.resize((int(W*s),int(H*s)),Image.LANCZOS).save(out)
