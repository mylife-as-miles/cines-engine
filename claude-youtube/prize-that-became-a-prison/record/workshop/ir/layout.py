import sys, json, math, itertools; sys.path.insert(0,"$WORK/ir")
from proj import cam
TOP=0.86
def boxc(c, L, W, Hh, turn, z0):
    a=math.radians(turn); u=(math.cos(a),math.sin(a)); v=(-u[1],u[0]); out=[]
    for s,t,h in itertools.product((-.5,.5),(-.5,.5),(0,1)):
        out.append((c[0]+s*L*u[0]+t*W*v[0], c[1]+s*L*u[1]+t*W*v[1], z0+h*Hh))
    return out
def objs(L):
    o={}
    o["case"]=boxc(L["case"][:2],0.40,0.25,0.66,L["case"][2]+90,TOP)   # width runs along file Y = turn+90
    o["tote"]=boxc(L["tote"][:2],0.35,0.16,0.30,L["tote"][2],TOP)
    o["duf"]=boxc(L["duf"][:2],0.75,0.35,0.33,L["duf"][2],TOP)
    for n,(p,ez) in (("dawnH",(L["dawn"],1.52)),("AH",(L["A"],1.59)),("BH",(L["B"],1.55))):
        o[n]=boxc(p,0.2,0.2,0.26,0,ez-0.12)
    o["panel"]=[(-2.78,0.06+dy,z) for dy in (-0.06,0.06) for z in (1.23,1.83)]
    o["troffer"]=[(x,y,2.55) for x in (-0.6,0.6) for y in (-0.3,0.3)]
    return o
def report(cams, L):
    for c in cams:
        P=cam(c["loc"],c["aim"],c["lens"])
        print("==", c["name"])
        for n,ps in objs(L).items():
            q=[P(p) for p in ps]; xs=[a for a,b in q]; ys=[b for a,b in q]
            print(f"  {n:8s} x {min(xs):5d}..{max(xs):5d}  y {min(ys):5d}..{max(ys):5d}")
if __name__=="__main__":
  L=json.loads(sys.argv[1]); cams=json.loads(sys.argv[2])
  report(cams, L)
