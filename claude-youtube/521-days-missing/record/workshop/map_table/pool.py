import math
TOP=0.76
def w(lx,ly):
    t=math.radians(-3.5); c,s=math.cos(t),math.sin(t)
    return (c*lx-s*ly-0.05, s*lx+c*ly)
def fr(u,v): return w((u-0.5)*1.2,(0.5-v)*0.8)
pts={"utah":fr(0.62,0.62),"oregon":fr(0.18,0.30),"centre":fr(0.5,0.5),"NW":fr(0,0),"NE":fr(1,0),"SE":fr(1,1),"SW":fr(0,1),
     "mid":fr(0.40,0.46),"N_edge":fr(0.5,0),"S_edge":fr(0.5,1),"W_edge":fr(0,0.5),"E_edge":fr(1,0.5)}
def irr(head,aim,cone,blend,p):
    d=[p[0]-head[0],p[1]-head[1],TOP-head[2]]; L=math.sqrt(sum(x*x for x in d)); dn=[x/L for x in d]
    a=[aim[i]-head[i] for i in range(3)]; La=math.sqrt(sum(x*x for x in a)); an=[x/La for x in a]
    ca=sum(dn[i]*an[i] for i in range(3)); ch=math.cos(math.radians(cone/2)); sm=(1-ch)*blend
    if ca<=ch: return 0.0, math.degrees(math.acos(min(1,ca)))
    t=ca-ch; f=1.0
    if t<sm: x=t/sm; f=x*x*(3-2*x)
    return f*(-dn[2])/(L*L), math.degrees(math.acos(min(1,ca)))
def show(name,head,aim,cone,blend,keys):
    ref=irr(head,aim,cone,blend,pts[keys[0]])[0] or 1
    print(name, " ".join(f"{k}:{irr(head,aim,cone,blend,pts[k])[0]/ref:.2f}({irr(head,aim,cone,blend,pts[k])[1]:.0f})" for k in keys))
print({k:(round(v[0],3),round(v[1],3)) for k,v in pts.items()})
K=["centre","utah","oregon","mid","NW","NE","SE","SW","N_edge","S_edge","W_edge","E_edge"]
show("sheet_now",(0.93,0.425,TOP+0.47),(-0.08,-0.02,TOP),60,0.9,K)
for h in [(0.93,0.43,TOP+0.62),(0.95,0.40,TOP+0.70)]:
  for aim in [(-0.12,0.0,TOP),(-0.2,0.02,TOP),(-0.3,0.0,TOP)]:
    for cone,bl in [(62,1.0),(70,1.0),(56,1.0)]:
      show(f"sheet h{h[2]-TOP:.2f} aim{aim[:2]} c{cone}",h,aim,cone,bl,K)

def grid(name,head,aim,cone,blend):
    ref=irr(head,aim,cone,blend,pts["mid"])[0] or 1
    print(name)
    for v in [0.0,0.15,0.3,0.45,0.6,0.75,0.9,1.0]:
        row=[]
        for u in [0.0,0.12,0.25,0.37,0.5,0.62,0.75,0.87,1.0]:
            row.append(f"{irr(head,aim,cone,blend,fr(u,v))[0]/ref:4.2f}")
        print("   "," ".join(row))
print()
grid("now",(0.93,0.425,TOP+0.47),(-0.08,-0.02,TOP),60,0.9)
grid("A NE high",(0.93,0.43,TOP+0.62),(-0.25,0.0,TOP),70,1.0)
grid("B NE higher",(1.0,0.45,TOP+0.75),(-0.30,0.0,TOP),62,1.0)
grid("C NE higher aim far",(1.0,0.45,TOP+0.75),(-0.40,0.05,TOP),60,1.0)
grid("D N high",(0.75,0.58,TOP+0.80),(-0.25,-0.05,TOP),64,1.0)
grid("E NE very high",(1.0,0.45,TOP+0.95),(-0.30,0.0,TOP),60,1.0)
grid("F NE very high, in",(0.88,0.42,TOP+0.95),(-0.25,-0.02,TOP),62,1.0)
grid("G NE very high aim far",(0.95,0.45,TOP+0.95),(-0.40,0.0,TOP),56,1.0)
print()
U=pts["utah"]; O=pts["oregon"]; cam=(0.32284,-0.29879)
def lerp(a,b,t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
line=[("fg20",lerp(cam,U,0.66)),("fg25",lerp(cam,U,0.83)),("utah",U)]+[(f"s{int(t*100)}",lerp(U,O,t)) for t in (0.25,0.5,0.75)]+[("oregon",O),("beyond",lerp(U,O,1.25)),("beyond2",lerp(U,O,1.5))]
def lowshow(name,head,aim,cone,blend):
    ref=irr(head,aim,cone,blend,U)[0] or 1
    print(name, " ".join(f"{k}:{irr(head,aim,cone,blend,p)[0]/ref:.2f}({irr(head,aim,cone,blend,p)[1]:.0f})" for k,p in line))
    d=[U[0]-head[0],U[1]-head[1],TOP-head[2]]; print("   utah elev", round(math.degrees(math.atan2(-d[2],math.hypot(d[0],d[1]))),1), "dist", round(math.sqrt(sum(x*x for x in d)),3))
lowshow("now",(-0.20,0.505,TOP+0.25),(0.14,-0.16,TOP),52,0.6)
g=((O[0]-U[0]),(O[1]-U[1])); L=math.hypot(*g); g=(g[0]/L,g[1]/L); side=(g[1],-g[0])
print("g",g,"side",side, "span", L)
for t,off,h,cone,bl,at in [(0.6,0.42,0.40,66,0.7,0.5),(0.6,0.42,0.40,60,0.6,0.45),(0.7,0.40,0.36,62,0.7,0.5),(0.5,0.45,0.42,60,0.7,0.5),(0.8,0.40,0.38,60,0.7,0.55)]:
    m=lerp(U,O,t); head=(m[0]+side[0]*off, m[1]+side[1]*off, TOP+h); a=lerp(U,O,at)
    lowshow(f"t{t} off{off} h{h} c{cone} b{bl} at{at} head{tuple(round(x,3) for x in head)}",head,(a[0],a[1],TOP),cone,bl)
