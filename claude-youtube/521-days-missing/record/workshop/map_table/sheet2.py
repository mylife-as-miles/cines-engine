exec(open("frame.py").read().split('print("utah"')[0])
import math
corners={k:w(x,y) for k,(x,y) in dict(tl=(-0.6,0.4),tr=(0.6,0.4),br=(0.6,-0.4),bl=(-0.6,-0.4)).items()}
for lampb in ((0.86,0.50),(0.92,0.42)):
  lamp_pts=[(lampb[0]+dx,lampb[1]+dy,TOP+z) for dx in (-0.13,0.13) for dy in (-0.13,0.13) for z in (0,0.3,0.5,0.56)]
  for loc,aim,lens in (((-0.05,-1.0,TOP+2.3),(-0.05,0.0,TOP),50),((-0.02,-0.95,TOP+2.4),(-0.05,0.01,TOP),50),((0.0,-1.1,TOP+2.3),(-0.05,0.0,TOP),50),((0.0,-0.85,TOP+2.5),(-0.05,0.0,TOP),50)):
    pc={k:proj(loc,aim,lens,p)[:2] for k,p in corners.items()}
    lp=[proj(loc,aim,lens,p) for p in lamp_pts]
    f=norm(sub(aim,loc))
    print(lampb, loc, lens, "tilt %.1f"%math.degrees(math.acos(-f[2])), {k:(round(a,3),round(b,3)) for k,(a,b) in pc.items()}, "lamp x>=%.2f"%min(p[0] for p in lp))
