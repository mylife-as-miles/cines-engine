import numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0,'.')
from lab import U, FILES, FIRST, staves, nm, TRE, BAS
def detect(f):
    a=np.array(Image.open(U+f+'-image.png').convert('L')).astype(int); ink=a<140
    st=staves(a); clean=ink.copy()
    for s in st:
        for y in s:
            for yy in (int(np.floor(y)), int(np.ceil(y))):
                above=ink[yy-2]; below=ink[yy+2]; clean[yy]&= (above|below)
    filled=nd.binary_fill_holes(clean)
    yy,xx=np.mgrid[-3:4,-3:4]; k=(xx**2/3.2**2+yy**2/2.8**2)<=1
    op=nd.binary_opening(filled,structure=k)
    lab,n=nd.label(op); out=[]
    for i,sl in enumerate(nd.find_objects(lab)):
        h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
        m=(lab[sl]==i+1); cy,cx=nd.center_of_mass(m); cy+=sl[0].start; cx+=sl[1].start
        out.append((cx,cy,w,h,m.sum(), sl))
    return a,st,out
if __name__=='__main__':
    for f in FILES:
        a,st,heads=detect(f); systems=[(st[i],st[i+1]) for i in range(0,len(st)-1,2)]
        for (rh,lh),b in zip(systems,FIRST[f]):
            sp=(rh[4]-rh[0])/4; top=rh[0]-8*sp; bot=lh[4]+8*sp; mid=(rh[4]+lh[0])/2
            print(f'=== system from bar {b} (staff spacing {sp:.1f})')
            for cx,cy,w,h,area,sl in sorted(heads,key=lambda z:z[0]):
                if not (top<cy<bot) or w>40 or area<40: continue
                stf,base=(rh,'R') if cy<mid else (lh,'L')
                # a chord of seconds or stacked heads: split tall blobs into heads of ~sp height
                nh=max(1,int(round(h/(sp*1.05))))
                ys=[cy] if nh==1 else list(np.linspace(sl[0].start+sp/2, sl[0].stop-sp/2, nh))
                for y in ys:
                    k=round((stf[4]-y)/(sp/2))
                    print(f'  x{cx:6.0f} {base} k{k:+3d} bass:{nm(BAS,k):4s} treb:{nm(TRE,k):4s} w{w:2d} h{h:2d}{" (split)" if nh>1 else ""}')
