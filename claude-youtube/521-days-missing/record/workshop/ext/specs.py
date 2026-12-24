import math
from look import inv
C={}
def L(h):
    if h not in C:
        t=[int(h[i:i+2],16) for i in (0,2,4)]; b,e=inv(t); C[h]=tuple(round(float(x),4) for x in b)
        if e>3: print("far", h, e)
    return C[h]
def sunv(tx,ty,el):
    n=math.hypot(tx,ty); e=math.radians(el); return (tx/n*math.cos(e),ty/n*math.cos(e),math.sin(e))
SKY={
"house_day":dict(ramp=[(0,L("cfd8cc")),(.035,L("a9cad2")),(.11,L("6ea9cb")),(.26,L("3a80b9")),(.50,L("1f609f")),(.85,L("154a83"))],
  sun=sunv(-.8,-.6,17), low=(L("ecd6ac"),.045,.30,.35), glow=None,
  streaks=dict(k=.75,scale=1.1,lo=.47,hi=.74,rgb=L("e9ecea"),rgb_sun=L("f6e8cc"),seed=(3.1,1.7,0),turn=20,stretch=.4),
  heaps=dict(k=.96,scale=4.2,flat=2.7,lo=.545,hi=.66,lit=L("fbf0da"),shade=L("8fa3ba"),z0=(.02,.09),z1=(.26,.50),seed=(2.3,7.1,.4)),
  dome=((.115,.235,.52),(.20,.29,.42),(.16,.13,.10))),
"house_night":dict(ramp=[(0,L("4d959a")),(.04,L("358390")),(.13,L("1f6480")),(.30,L("124762")),(.55,L("0a3049")),(.9,L("072238"))],
  sun=sunv(-.8,-.6,18), low=(L("7ab0a6"),.05,.25,.25), glow=None,
  milk=(L("2a6f8a"),(0.45,-0.55,0.70),.20,.10),
  streaks=dict(k=.60,scale=1.0,lo=.48,hi=.78,rgb=L("86b4b8"),seed=(8.2,4.9,0),turn=-15,stretch=.3),
  heaps=dict(k=.9,scale=4.0,flat=3.2,lo=.56,hi=.68,lit=L("9cc4c2"),shade=L("1f5068"),z0=(.02,.08),z1=(.16,.34),seed=(5.5,2.2,.9)),
  stars=.55, dome=((.010,.036,.082),(.016,.050,.085),(.012,.012,.012))),
"road_day":dict(ramp=[(0,L("efcf98")),(.03,L("e3cda6")),(.085,L("b9c7c0")),(.17,L("7fafc9")),(.32,L("4386bd")),(.60,L("2264a5"))],
  sun=sunv(-.96,-.28,14), low=(L("f7cd86"),.06,.35,.45), glow=None,
  streaks=dict(k=.8,scale=1.0,lo=.46,hi=.74,rgb=L("efe6da"),rgb_sun=L("fbdcae"),seed=(1.2,9.3,0),turn=60,stretch=.35),
  heaps=dict(k=.96,scale=3.6,flat=2.8,lo=.55,hi=.665,lit=L("fde6bf"),shade=L("8b91ad"),z0=(.03,.10),z1=(.24,.44),seed=(4.1,3.3,.2)),
  dome=((.115,.22,.50),(.24,.27,.34),(.16,.12,.08))),
"road_night":dict(ramp=[(0,L("7f86b4")),(.035,L("5f7bb0")),(.11,L("345f9a")),(.25,L("19427a")),(.50,L("0d2a58")),(.85,L("081c40"))],
  sun=sunv(-.62,.78,20), low=(L("a79cc0"),.04,.30,.45), glow=(L("2c4f80"),9.0,.35),
  milk=(L("35508f"),(-0.62,-0.35,0.70),.22,.12),
  streaks=dict(k=.55,scale=1.0,lo=.48,hi=.78,rgb=L("8fa3cc"),seed=(6.6,2.9,0),turn=70,stretch=.3),
  heaps=dict(k=.85,scale=3.8,flat=3.4,lo=.57,hi=.69,lit=L("a9b4d6"),shade=L("2b3f74"),z0=(.02,.08),z1=(.14,.30),seed=(7.7,1.1,.6)),
  stars=.6, dome=((.012,.030,.090),(.020,.040,.095),(.010,.010,.013))),
}
CAMS={"wide":((-20.5,-12.2,1.1),(1.9,7.75,1.1),24,.12),"day_response":((-1.05,0,.62),(-.2,400,.62),40,.08),"stop":((-5.3,496,1),(-5.3+13.9,496+99,1),40,-.09),"night_away":((.06,0,.42),(.6,450,.42),50,.07),
 "road_far":((0,0,0),(math.cos(math.radians(68-2.5)),math.sin(math.radians(68-2.5)),0),135,.35*9/16)}
