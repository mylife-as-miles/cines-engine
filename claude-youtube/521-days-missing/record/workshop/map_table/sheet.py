exec(open("frame.py").read().split('print("utah"')[0])
corners={k:w(x,y) for k,(x,y) in dict(tl=(-0.6,0.4),tr=(0.6,0.4),br=(0.6,-0.4),bl=(-0.6,-0.4)).items()}
board={k:w(x*1.04,y*1.05) for k,(x,y) in dict(tl=(-0.6,0.4),tr=(0.6,0.4),br=(0.6,-0.4),bl=(-0.6,-0.4)).items()}
lampb=(0.74,0.47); import math
lamp_pts=[(lampb[0]+dx,lampb[1]+dy,TOP+z) for dx in (-0.13,0.13) for dy in (-0.13,0.13) for z in (0,0.3,0.5,0.56)]
table={k:(x,y,TOP) for k,(x,y) in dict(tl=(-1,0.6),tr=(1,0.6),br=(1,-0.6),bl=(-1,-0.6)).items()}
for loc,aim,lens in (((0.12,-1.05,TOP+2.2),(-0.04,0.03,TOP),50),((0.10,-0.95,TOP+2.3),(-0.04,0.04,TOP),50),((0.18,-1.0,TOP+2.05),(-0.03,0.02,TOP),46)):
    print("cam",loc,aim,lens)
    print("  sheet", {k:tuple(round(c,3) for c in proj(loc,aim,lens,p)[:2]) for k,p in corners.items()})
    print("  board", {k:tuple(round(c,3) for c in proj(loc,aim,lens,p)[:2]) for k,p in board.items()})
    print("  table", {k:tuple(round(c,3) for c in proj(loc,aim,lens,p)[:2]) for k,p in table.items()})
    lp=[proj(loc,aim,lens,p) for p in lamp_pts]
    print("  lamp x %.2f..%.2f y %.2f..%.2f"%(min(p[0] for p in lp),max(p[0] for p in lp),min(p[1] for p in lp),max(p[1] for p in lp)))
    f=norm(sub(aim,loc)); print("  tilt from vertical %.1f deg"%math.degrees(math.acos(-f[2])))
