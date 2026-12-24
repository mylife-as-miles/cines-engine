"""lt.py: the letters' and edges' graded colours in the r_* pictures"""
import numpy as np, sys
from PIL import Image
def im(n): return np.asarray(Image.open(f"r_{n}_graded.png").convert("RGB")).astype(int)
W=np.array([.2126,.7152,.0722])
for n in ("phone_one_on_word","phone_one_off_word"):
    a=im(n); k=a.shape[1]/1920; print(n)
    for s,x0,x1 in (("figures",436 if "_on_" in n else 328,812),("PM",1084,1362)):
        o=[]
        for t,y in (("top",768),("upper",795),("mid",830),("lower",865),("foot",900)):
            Y=int(y*k); r=a[Y,int(x0*k):int(x1*k)]; l=r@W; m=l>np.percentile(l,70); o.append((t,r[m].mean(0).astype(int).tolist(),round(l[m].mean())))
        print("  ",s,o)
for n in ("phones_00","phones_01"):
    a=im(n); k=a.shape[1]/1920; o=[]
    for s,x,y in (("coral top",594,392),("L hi",492,450),("L mid",492,600),("L lo",492,750),("R hi",696,450),("R mid",696,600),("R lo",696,750),("foot",594,794),("cobalt top",1326,392),("L mid",1226,600),("L lo",1226,750),("R mid",1428,600),("R lo",1428,750),("foot",1326,794)):
        X,Y=int(x*k),int(y*k); w=a[Y-2:Y+3,X-2:X+3].reshape(-1,3); o.append((s,w[np.argmax(w.sum(1))].tolist()))
    print(n,o)
