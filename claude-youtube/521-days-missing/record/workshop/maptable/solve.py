import math, sys
import numpy as np
TOP=0.76; BOARD_T=0.010; PAPER_TOP=TOP+BOARD_T+0.00004+0.00012
SHEET_W,SHEET_H=1.2,0.8; SHEET_C=(-0.05,0.0); TURN=-3.5
PINS={"utah":(0.62,0.62),"oregon":(0.18,0.30)}
HEAD_R=float(sys.argv[1]) if len(sys.argv)>1 else 0.0045
HEAD_H=0.0145; LEAN=4.0; STRING_H=0.006
def s2w(lx,ly,dz=0.0):
    c,s=math.cos(math.radians(TURN)),math.sin(math.radians(TURN))
    return np.array([SHEET_C[0]+c*lx-s*ly, SHEET_C[1]+s*lx+c*ly, PAPER_TOP+dz])
def f2s(u,v): return ((u-0.5)*SHEET_W,(0.5-v)*SHEET_H)
pts={k:s2w(*f2s(*uv)) for k,uv in PINS.items()}
ax={}
for k,o in (("utah","oregon"),("oregon","utah")):
    g=pts[o]-pts[k]; g[2]=0; g/=np.linalg.norm(g)
    a=np.array([0,0,1.0])+g*math.tan(math.radians(LEAN)); a/=np.linalg.norm(a); ax[k]=(pts[k],a)
def shaft(b,a,h): return b+a*(h/a[2])
def look(loc,aim):
    f=np.array(aim)-np.array(loc); f/=np.linalg.norm(f)
    r=np.cross(f,[0,0,1.0]); r/=np.linalg.norm(r); u=np.cross(r,f)
    return f,r,u
def proj(p,loc,aim,lens,W=1280,H=720):
    f,r,u=look(loc,aim); d=np.array(p)-np.array(loc)
    z=d@f; x=d@r; y=d@u
    k=lens/36.0
    return (W*(0.5+k*x/z), H*(0.5-k*(W/H)*y/z), z)
def blur_px(d,s,lens,N,W=1280):
    f=lens/1000.0
    b=f*f/(N*(s-f))*abs(d-s)/d   # metres on sensor
    return b*1000/36*W
bu,au=ax["utah"]; bo,ao=ax["oregon"]
g=bo-bu; g[2]=0; g/=np.linalg.norm(g); side=np.array([-g[1],g[0],0])
def low(back,off,dz,lens,fwd=0.45,aimside=0.03,aimz=0.009,focus_t=0.02,N=8):
    head=np.array([bu[0],bu[1],PAPER_TOP+HEAD_H])
    loc=head-g*back+side*off; loc[2]=PAPER_TOP+dz
    aim=head+g*fwd-side*aimside; aim[2]=PAPER_TOP+aimz
    out={}
    for name,p in (("utah_head",shaft(bu,au,HEAD_H)),("utah_str",shaft(bu,au,STRING_H)),("utah_base",bu),
                   ("oregon_head",shaft(bo,ao,HEAD_H)),("oregon_str",shaft(bo,ao,STRING_H)),("oregon_base",bo)):
        out[name]=proj(p,loc,aim,lens)
    # paper far edges along the view: sample sheet border
    border=[]
    for i in range(200):
        t=i/199
        for lx,ly in ((-0.6+1.2*t,0.4),(-0.6,-0.4+0.8*t)):
            x,y,z=proj(s2w(lx,ly),loc,aim,lens)
            if 0<=x<=1280 and z>0: border.append((x,y))
    tbl=[]
    for i in range(200):
        t=i/199
        for p in ((-1.2+2.4*t,0.65,TOP),(-1.2,-0.65+1.3*t,TOP)):
            x,y,z=proj(p,loc,aim,lens)
            if 0<=x<=1280 and z>0: tbl.append((x,y))
    win=[proj((-2.2,yy,zz),loc,aim,lens) for yy in (0.55,1.55) for zz in (0.95,2.15)]
    # focus point: along the span from utah string point by focus_t
    fp=shaft(bu,au,STRING_H)+ (shaft(bo,ao,STRING_H)-shaft(bu,au,STRING_H))*focus_t
    s=proj(fp,loc,aim,lens)[2]
    print(f"loc={np.round(loc,4)} aim={np.round(aim,4)} lens={lens} focus z={s:.3f} N={N}")
    for k,v in out.items(): print(f"  {k:12s} x={v[0]/1280:.3f} y={v[1]/720:.3f} z={v[2]:.3f} blur={blur_px(v[2],s,lens,N):.0f}px")
    hz=out["oregon_head"][2]; print(f"  oregon head size {HEAD_R*2*lens/36/hz*1280/1000*1000:.0f}px  utah head {HEAD_R*2*lens/36/out['utah_head'][2]*1280:.0f}px")
    if border: print(f"  paper border visible y range min {min(b[1] for b in border)/720:.3f}")
    if tbl: print(f"  table far edge y min {min(b[1] for b in tbl)/720:.3f} max {max(b[1] for b in tbl)/720:.3f}")
    print("  window", [(round(w[0]/1280,2),round(w[1]/720,2)) for w in win])
    return loc,aim
for args in [(0.22,0.16,0.055,65),(0.22,0.15,0.055,62),(0.22,0.17,0.05,65)]:
    low(*args)

print("=========== solve aim")
def aim_for(loc, target_px, p, lens):
    d0=np.array(p)-loc; yaw=math.atan2(d0[1],d0[0]); pit=math.atan2(d0[2],math.hypot(d0[0],d0[1]))
    def f(yw,pt):
        aim=loc+np.array([math.cos(pt)*math.cos(yw),math.cos(pt)*math.sin(yw),math.sin(pt)])
        x,y,z=proj(p,loc,aim,lens); return np.array([x/1280-target_px[0], y/720-target_px[1]]), aim
    for it in range(50):
        e,aim=f(yaw,pit)
        if np.abs(e).max()<1e-7: break
        h=1e-5
        J=np.column_stack([(f(yaw+h,pit)[0]-e)/h,(f(yaw,pit+h)[0]-e)/h])
        dy,dp=np.linalg.solve(J,-e); yaw+=dy; pit+=dp
    return aim
def run(back,off,dz,lens,tx=0.70,ty=0.62,N=8,ft=0.03):
    head=np.array([bu[0],bu[1],PAPER_TOP+HEAD_H])
    loc=head-g*back+side*off; loc[2]=PAPER_TOP+dz
    aim=aim_for(loc,(tx,ty),shaft(bu,au,HEAD_H),lens)
    out={}
    for name,p in (("utah_head",shaft(bu,au,HEAD_H)),("utah_str",shaft(bu,au,STRING_H)),("utah_base",bu),
                   ("oregon_head",shaft(bo,ao,HEAD_H)),("oregon_base",bo)):
        out[name]=proj(p,loc,aim,lens)
    fp=shaft(bu,au,STRING_H)+(shaft(bo,ao,STRING_H)-shaft(bu,au,STRING_H))*ft
    s=proj(fp,loc,aim,lens)[2]
    border=[];tbl=[]
    for i in range(400):
        t=i/399
        for lx,ly in ((-0.6+1.2*t,0.4),(-0.6,-0.4+0.8*t)):
            x,y,z=proj(s2w(lx,ly),loc,aim,lens)
            if 0<=x<=1280 and z>0: border.append((x,y))
        for p in ((-1.2+2.4*t,0.65,TOP),(-1.2,-0.65+1.3*t,TOP)):
            x,y,z=proj(p,loc,aim,lens)
            if 0<=x<=1280 and z>0: tbl.append((x,y))
    win=[proj((-2.2,yy,zz),loc,aim,lens) for yy in (0.55,1.55) for zz in (0.95,2.15)]
    print(f"back={back} off={off} dz={dz} lens={lens} N={N} loc={np.round(loc,5).tolist()} aim={np.round(aim,5).tolist()} focus_z={s:.3f}")
    for k,v in out.items(): print(f"  {k:12s} x={v[0]/1280:.3f} y={v[1]/720:.3f} z={v[2]:.3f} blur={blur_px(v[2],s,lens,N):.0f}px")
    print(f"  oregon head {HEAD_R*2*lens/36/out['oregon_head'][2]*1280:.0f}px  utah head {HEAD_R*2*lens/36/out['utah_head'][2]*1280:.0f}px")
    if border: print(f"  paper border y min {min(b[1] for b in border)/720:.3f} max {max(b[1] for b in border)/720:.3f}")
    if tbl: print(f"  table far edge y {min(b[1] for b in tbl)/720:.3f}..{max(b[1] for b in tbl)/720:.3f}")
    print("  window", [(round(w[0]/1280,2),round(w[1]/720,2)) for w in win])
    return loc,aim
for a in [(0.22,0.16,0.055,65),(0.22,0.14,0.055,62),(0.22,0.18,0.06,62),(0.24,0.16,0.05,62)]:
    run(*a)
