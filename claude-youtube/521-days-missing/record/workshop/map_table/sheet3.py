exec(open("frame.py").read().split('print("utah"')[0])
import math
corners={k:w(x,y) for k,(x,y) in dict(tl=(-0.6,0.4),tr=(0.6,0.4),br=(0.6,-0.4),bl=(-0.6,-0.4)).items()}
lamp_pts=[(x,y,TOP+z) for x in (0.93,1.11) for y in (0.41,0.59) for z in (0,0.03)]+[(0.95,0.45,TOP+0.5)]+[(x,y,TOP+z) for x in (0.84,1.0) for y in (0.34,0.48) for z in (0.38,0.53)]
for loc,aim,lens in (((-0.05,-1.05,TOP+2.45),(-0.05,0.0,TOP),55),((-0.06,-1.1,TOP+2.6),(-0.06,0.0,TOP),58),((-0.04,-1.0,TOP+2.7),(-0.05,0.0,TOP),56),((-0.08,-1.15,TOP+2.5),(-0.06,0.0,TOP),56)):
    pc={k:proj(loc,aim,lens,p)[:2] for k,p in corners.items()}
    lp=[proj(loc,aim,lens,p) for p in lamp_pts]
    f=norm(sub(aim,loc))
    print(loc, lens, "tilt %.1f"%math.degrees(math.acos(-f[2])), {k:(round(a,3),round(b,3)) for k,(a,b) in pc.items()}, "lamp x>=%.3f"%min(p[0] for p in lp), "table east edge x at y=-0.6: %.3f"%proj(loc,aim,lens,(1.2,-0.6,TOP))[0])
