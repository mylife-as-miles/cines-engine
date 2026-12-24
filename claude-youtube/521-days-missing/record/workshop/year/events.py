"""events.py SHOT..: gfx3/events/<shot>.json, what a viewer sees land, computed from the shot's own code (tile clocks, letter clocks, camera path)."""
import sys,os; sys.path.insert(0,'$WORK/year'); from landings import *
UP=1-1.35/2.35; OUT=os.environ.get('EVOUT','/home/user/cines-engine/claude-youtube/521-days-missing/gfx3/events/'); os.makedirs(OUT,exist_ok=True)
def letters(at,dur,w,which):
    """when letter `which` of name w first stands upright, when it has settled, and its x on screen then"""
    n=len(w); i=which%n; T=np.arange(0,dur,1/480); a=b=x=None
    for t in T:
        r=at(t); d=[d for d in r["signs"] if d["w"]==w]
        if not d: continue
        d=d[0]; sp=d.get("split") or n; q=(d["p"]*1.7-.7*i/max(1,min(sp,n)-1)) if i<sp else (d.get("p2",0.)*1.7-.7*(i-sp)/max(1,n-sp-1))
        if a is None and q>=UP: a=t; W=Yw(at)[w]; v=r["cam"].mat(16/9)@np.r_[d["o"]+d["x"]*((i+.5)/n-.5)*d["s"]*W+d["u"]*.5*d["s"],1]; x=v[0]/v[3]*.5+.5
        if q>=1: b=t; break
    return a,b,float(x)
WORDS={}
def Yw(at): return WORDS["w"]
def brake(at,dur):
    T=np.arange(0,dur-1/240,1/240); E=np.array([at(t)["cam"].eye for t in T]); v=np.convolve(np.linalg.norm(np.diff(E,axis=0),axis=1)*240,np.ones(9)/9,'same'); a=np.gradient(v)*240
    return lambda lo,hi:(lambda j:(T[j],v[max(int(np.argmax(v[4:j]))+4,4)],T[int(np.argmax(v[4:j]))+4],v[min(j+36,len(v)-6)],T[min(j+36,len(v)-6)]))(int(lo*240)+int(np.argmin(a[int(lo*240):int(hi*240)])))
def r3(x): return round(float(x),3)
def r2(x): return round(float(np.clip(x,0,1)),2)
for sh in sys.argv[1:]:
    dur,at,g=load(sh); import shots_year as Y
    f=Y.make(sh,g,dur); WORDS["w"]={k:v["w"] for k,v in f.Y.words.items()}; dur,L,_,_=tiles(sh); B=brake(at,dur); by={a[1]:a for a in L}; ev=[]
    def pat(a,b,ks=None): q=[x for x in L if a<=x[0]<=b and (ks is None or x[1] in ks)]; return q[0][0],q[-1][0],(len(q)-1)/(q[-1][0]-q[0][0]),len(q),np.average([x[2] for x in q],weights=[x[4] for x in q])
    if sh=="v2-04-01":
        ev.append([r3(by[62][0]),f"three glazed tiles fall flat right before the lens: 29 July at {by[61][0]:.3f} (x {by[61][2]:.2f}), 30 July at {by[62][0]:.3f} (x {by[62][2]:.2f}), 31 July at {by[63][0]:.3f} (x {by[63][2]:.2f})",r2(by[62][2]),1.0])
        s,e,rt,n,x=pat(0,9,range(64,94)); ev.append([r3(s),f"patter: the tiles of August turn over and land, start {s:.3f}, end {e:.3f}, {rt:.0f} tiles a second ({n} tiles), from close to the lens towards the name",r2(x),.6])
        t=by[91][0]; r=at(t); d=[d for d in r["signs"] if d["w"]=="AUGUST 2025"][0]; v=r["cam"].mat(16/9)@np.r_[d["o"]+d["x"]*(3/11-.5)*d["s"]*Yw(at)["AUGUST 2025"]+d["u"]*.5*d["s"],1]; x=v[0]/v[3]*.5+.5
        ev.append([r3(t),f"AUGUST comes into full view: the last tile that stands in front of it, 28 August, falls flat (the row before the name falls from {by[87][0]:.3f} to {by[93][0]:.3f}; the letters already stand behind it)",r2(x),.5])
        ev.append([r3(by[94][0]),"the last tile of August, the 31st, lands at the foot of the name; no tile turns after it",r2(by[94][2]),.35])
        t,v0,t0,v1,t1=B(.35,.9); ev.append([r3(t),f"the camera brakes hard at August ({v0:.0f} units a second at {t0:.2f}, {v1:.0f} at {t1:.2f})",.5,.7])
        a,b,x=letters(at,dur,"AUGUST 2025",10); ev.append([r3(a),f"AUGUST 2025 is complete: the last 5 swings upright (settled at {b:.3f})",r2(x),.6])
    if sh=="v2-04-03":
        s,e,rt,n,x=pat(0,.9); ev.append([0.0,f"patter: tiles turn over ahead of the lens and land, already running at the first frame, end {e:.2f}, {rt:.0f} tiles a second",r2(x),.5])
        t,v0,t0,v1,t1=B(.75,1.4); ev.append([r3(t),f"the camera brakes hard in front of December ({v0:.0f} units a second at {t0:.2f}, {v1:.0f} at {t1:.2f}, almost still from 1.25)",.5,.8])
        a,b,x=letters(at,dur,"DECEMBER 2025",7); ev.append([r3(a),f"DECEMBER stands: its last letter swings upright (settled at {b:.3f})",r2(x),.6])
        q=[x for x in L if x[0]>1.25]; ev.append([r3(q[0][0]),"single tiles land behind the name, one at a time, slower and slower: "+", ".join(f"{x[0]:.2f}" for x in q)+f" (x {q[0][2]:.2f} to {max(x[2] for x in q[:7]):.2f}, then again from {q[7][2]:.2f} to {q[-1][2]:.2f})",r2(q[0][2]),.2])
        a,b,x=letters(at,dur,"DECEMBER 2025",12); ev.append([r3(a),f"DECEMBER 2025 is complete: the last 5 swings upright (settled at {b:.3f})",r2(x),.7])
    if sh=="v2-04-04":
        s,e,rt,n,x=pat(0,.55); ev.append([0.0,f"patter: tiles turn over along the ring and land, already running at the first frame, end {e:.2f}, {rt:.0f} tiles a second",r2(x),.5])
        a,b,x=letters(at,dur,"MAY 2026",7); ev.append([r3(a),f"MAY 2026 is complete: the 6 swings upright (settled at {b:.3f})",r2(x),.7])
        t,v0,t0,v1,t1=B(.35,.9); ev.append([r3(t),f"the camera brakes hard at the end of its whip round the ring ({v0:.0f} units a second at {t0:.2f}, {v1:.0f} at {t1:.2f})",.5,.8])
        q=[x for x in L if x[0]>.62]; ev.append([r3(q[0][0]),"single tiles land far away at the upper right, very small: "+", ".join(f"{x[0]:.2f}" for x in q),r2(np.mean([x[2] for x in q])),.1])
        a,b,x=letters(at,dur,"MAY 2025",7); ev.append([r3(a),f"MAY 2025 is complete on the road below: the last 5 swings upright (settled at {b:.3f})",r2(x),.4])
    if sh=="v2-08-05":
        s,e,rt,n,x=pat(0,1.3); ev.append([r3(s),f"patter: the last tiles of October turn over and land, start {s:.2f}, end {e:.2f}, {rt:.0f} tiles a second ({n} tiles), far from the lens",r2(x),.25])
        ev.append([r3(by[521][0]),"the last tile of all, 1 November, touches down alone in front of the lens (it starts to lift at 1.45, its light comes on from 1.98 to 2.30)",r2(by[521][2]),1.0])
        for i,s_ in ((0,"the 5 stands up out of the water"),(1,"the 2 stands up out of the water"),(2,"521 is complete: the 1 stands up out of the water")): a,b,x=letters(at,dur,"521",i); ev.append([r3(a),f"{s_} (settled at {b:.3f})",r2(x),(.5,.5,.8)[i]])
    ev.sort(key=lambda e:e[0]); assert len(ev)<=6 and all(0<=e[0]<=dur and 0<=e[2]<=1 and 0<=e[3]<=1 for e in ev),ev
    open(OUT+sh+".json","w").write("[\n"+",\n".join("  "+json.dumps(e,ensure_ascii=False) for e in ev)+"\n]\n"); print(OUT+sh+".json"); print(open(OUT+sh+".json").read())
