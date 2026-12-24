import sys, os, importlib.util, numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing"; sys.path.insert(0,R+"/audio/tools"); S=os.environ["S"]
import score_v2 as new
sp=importlib.util.spec_from_file_location("old",S+"/agents/music/old/score_v2_old.py"); old=importlib.util.module_from_spec(sp); sp.loader.exec_module(old)
ck=new.clock(S+"/col/edl_before_voices.json"); F=new.Form(ck)
a,da=old.piece_one()[:2]; b,db,_,_=new.piece_one(F)
c,dc=old.piece_two()[:2]; d,dd,_,_=new.piece_two(ck["09.04"][1]-(ck["08.04"][0]-.04))
for nm,p,q in (("one",a,b),("two",c,d)):
    for k in p:
        P=sorted((n[2],round(n[0],3),n[1],n[3]) for n in p[k].notes); Q=sorted((n[2],round(n[0],3),n[1],n[3]) for n in q[k].notes)
        used=set(); miss=[]; dt=[]; dv=[]; dl=[]
        for x in P:
            m=[(abs(x[1]-y[1]),j) for j,y in enumerate(Q) if j not in used and y[0]==x[0] and abs(x[1]-y[1])<.12]
            if not m: miss.append((new.nm(x[0]),round(x[1],2),round(x[2],2))); continue
            j=min(m)[1]; used.add(j); y=Q[j]; dt.append(abs(x[1]-y[1])); dv.append(abs(x[3]-y[3])); dl.append(abs(x[2]-y[2]))
        ext=[(new.nm(y[0]),round(y[1],2),round(y[2],2)) for j,y in enumerate(Q) if j not in used]
        # curves
        def cur(z): 
            t=np.arange(0,max(da,dc),.25); e=sorted(z.cc); return np.array([([v for s,_,v in e if s<=x] or [0])[-1] for x in t])
        cv=np.abs(cur(p[k])-cur(q[k])).max() if p[k].cc or q[k].cc else 0
        print(nm,k,len(P),len(Q),"missing",miss[:6],"extra",ext[:6],"max dt %.3f dv %d dlen %.2f curve %d"%(max(dt or [0]),max(dv or [0]),max(dl or [0]),cv))
