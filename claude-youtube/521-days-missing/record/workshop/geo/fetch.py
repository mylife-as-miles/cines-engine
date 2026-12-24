import math,sys,os,subprocess
S=os.path.dirname(os.path.abspath(__file__))
def xy(la,lo,z): return (lo+180)/360*2**z,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*2**z
out=[]
for z,(n,s,w,e) in ((9,(47.2,36.6,-125.2,-107.8)),(11,(45.1,43.7,-118.3,-116.2))):
    x0,y0=xy(n,w,z); x1,y1=xy(s,e,z)
    xs=range(int(x0),int(x1)+1); ys=range(int(y0),int(y1)+1); print(z,xs,ys,len(xs)*len(ys))
    for x in xs:
        for y in ys:
            f=f'{S}/z{z}/{x}_{y}.png'
            if not os.path.exists(f): out.append(f'url="[private link]"\noutput="{f}"\n')
open(f'{S}/list.txt','w').write(''.join(out)); print(len(out))
