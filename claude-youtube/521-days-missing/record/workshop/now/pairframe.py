# two shots, one camera: the moves of 06-08 and 06-09 as one ride over both, with one common base zoom:  A(arc) D(dolly) m(own frame, 0..1 of the ride)
import sys, json; sys.path.insert(0,"tools"); import dolly
from pathlib import Path
base={'hold':[0.5,0.45],'depth':2.4,'wall':8.2,'mirror':1.35,'plain':True}; n1,n2=52,38; N=n1+n2-1
z,meta=dolly.load(Path("out/stages/relay_void"),"line_1100")
for A,D,m0 in (tuple(map(float,x.split(","))) for x in sys.argv[1:]):
    c=N*m0
    a={**base,'arc':round(A*(n1-1)/N,3),'dolly':round(D*(n1-1)/N,2),'mid':round(c/(n1-1),4)}
    b={**base,'arc':round(A*(n2-1)/N,3),'dolly':round(D*(n2-1)/N,2),'mid':round((c-n1)/(n2-1),4)}
    Z=[]
    for m in (a,b): d=object.__new__(dolly.Dolly); W=d.place(z,meta,m); Z.append(d.cover(W))
    f=round((max(Z)-1)*100+.05,2); a["frame"]=b["frame"]=f; print("ride",A,D,m0,"covers",[round(x,4) for x in Z]); print(json.dumps(a)); print(json.dumps(b))
