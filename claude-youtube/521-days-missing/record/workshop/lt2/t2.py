import sys,os; sys.path.insert(0,os.environ["S"]); from lutq import *
import re
ev=-0.3
for h in ("#E9A890","#E6A092","#D9A0A6","#B9A0BE","#9AA3C8","#7C9CCB","#7D7AA6","#8A86AE"): print(h,inv(h,ev))
def lin(h): v=[int(h[i:i+2],16)/255 for i in (1,3,5)]; return np.array([x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v])
src=open(os.environ["ROOT"]+"/scenes/stages/lake_town_mats.py").read()
PAL=dict(re.findall(r'(\w+)="(#[0-9A-Fa-f]{6})"',src[src.index("PAL = dict("):src.index("def P(k)")]))
PAL.update(dict(kv.split("=") for kv in sys.argv[1:]))
sun=np.array((1,.73,.48))*6.5; amb=np.array((.24,.25,.38))
hx=lambda p:"#%02X%02X%02X"%tuple(int(round(v)) for v in p)
for n,c,a in (("siding",.55,.7),("gdoor",.55,.7),("drive",.27,1),("lawn_light",.27,.9),("leaf_light",.5,.7),("jacket",.4,.9),("lining",.4,.9),("brick",.6,.7),("roof_light",.55,.9),("nroof0",.55,.9),("n0",.7,.7),("n1",.7,.7),("n2",.7,.7),("lot_green",.27,1),("rock",.6,.8),("sage_light",.5,.8),("timber",.5,.7),("suv",.5,.7)):
    A=lin(PAL[n]); s=fwd(A*(sun*c/np.pi+amb*a),ev); d=fwd(A*amb*a*.75,ev); w=np.array((.2126,.7152,.0722))
    print(f"{n:11s} sun {hx(s)} {s@w:4.0f}   shade {hx(d)} {d@w:4.0f}")
