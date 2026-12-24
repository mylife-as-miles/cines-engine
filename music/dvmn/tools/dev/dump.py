import sys
sys.path.insert(0,'.')
import omr
from read import NAMES, CLEF, name
FIX={'8b2252fd':[184,386,537,692,843,1002],'280e1060':[156,357,520,686,846,927,997]}
out=open('dump.txt','w')
for line in open('pages.txt'):
    p,b0=line.split(); b0=int(b0)
    im=omr.load(p); S=omr.staves(im)
    bl=FIX.get(p) or [x for x in omr.barlines(im,S[0]) if x>154]
    for k,st in enumerate(S):
        nm=NAMES[k]; cl=CLEF.get(nm,'t')
        lo=(S[k-1][4]+st[0])/2 if k>0 else None; hi=(st[4]+S[k+1][0])/2 if k+1<len(S) else None
        for b,(a,c) in enumerate(zip(bl[:-1],bl[1:])):
            hs=omr.heads(im,st,a+2,c-2,lo,hi)
            if b==0: hs=[h for h in hs if h[0]-a>38]
            if hs:
                out.write(f'{b0+b:2d} {nm:5s} w{c-a:.0f}: '+' '.join(f"{name(s,cl)}{f}@{x-a:.0f}" for x,s,f in hs)+'\n')
out.close()
