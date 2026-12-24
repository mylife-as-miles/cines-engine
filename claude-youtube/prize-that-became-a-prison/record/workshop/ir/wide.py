import sys, json; sys.path.insert(0,"$WORK/ir")
from proj import show
def pts(sx=1.75, sy=1.39, belt=0.95):
    x0,x1=sx-0.56,sx+0.38; y0,y1=sy-0.16,sy+1.11
    d={}
    for nx,x in (("l",x0),("r",x1)):
        for ny,y in (("f",y0),("b",y1)):
            for nz,z in (("lo",0),("hi",1.4)):
                d[f"sc_{nx}{ny}{nz}"]=(x,y,z)
    d["belt_end_l"]=(sx-0.39,y0-belt,0.6); d["belt_end_r"]=(sx+0.2,y0-belt,0.6)
    d["door_panel"]=(-2.78,0.06,1.53); d["door_top_far"]=(-2.8,0.76,2.13); d["door_bot_near"]=(-2.8,-0.16,0)
    d["dawn_head"]=(0.15,-0.8,1.6); d["dawn_feet"]=(0.15,-0.8,0); d["A_head"]=(-0.3,0.62,1.75); d["B_head"]=(-0.1,1.32,1.65)
    d["bench_fl"]=(-1,-0.4,0.86); d["bench_fr"]=(1,-0.4,0.86); d["bench_bl"]=(-1,0.4,0.86); d["bench_br"]=(1,0.4,0.86)
    return d
for c in json.loads(sys.argv[1]):
    kw=c.pop("pts",{}); show(c.pop("name","cam"), c, pts(**kw))
