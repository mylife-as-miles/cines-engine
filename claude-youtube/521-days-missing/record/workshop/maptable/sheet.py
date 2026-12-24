exec(open("solve.py").read().split("for args in")[0])
corners={"NW":s2w(-0.6,0.4),"NE":s2w(0.6,0.4),"SE":s2w(0.6,-0.4),"SW":s2w(-0.6,-0.4)}
for loc,aim,lens in [((-0.04,-1.0,TOP+2.7),(-0.05,0.0,TOP),56),((-0.04,-1.0,TOP+2.7),(-0.05,0.0,TOP),63),((-0.04,-1.0,TOP+2.7),(-0.03,0.02,TOP),64),((0.0,-1.0,TOP+2.7),(-0.02,0.0,TOP),65)]:
    print(loc,aim,lens)
    for k,p in corners.items():
        x,y,z=proj(p,loc,aim,lens); print(f"   {k} {x:.0f} {y:.0f}")
    for k in ("utah","oregon"):
        b,a=ax[k]; x,y,z=proj(shaft(b,a,HEAD_H),loc,aim,lens); print(f"   {k} head {HEAD_R*2*lens/36/z*1280:.1f}px at {x:.0f},{y:.0f}")
    for nm,p in (("spool",(0.68,0.2,TOP)),("pencil",(0.6,-0.15,TOP)),("tableNE",(1.2,0.65,TOP)),("lamphead",(0.82,0.58,TOP+0.55)),("lampbase",(0.95,0.5,TOP))):
        x,y,z=proj(p,loc,aim,lens); print(f"   {nm} {x:.0f} {y:.0f}")
