import sys; sys.path.insert(0,"$WORK/bsmt/")
from sk3 import *
on=(1.,.40,.055); cl=(1.,.60,.09)
glow=((-1.45,-2.0,1.96),225*3,GL); rim=((-2.3,-1.3,2.2),800,GL); lf=((2.3,-1.3,2.1),224,GL); back=((2.0,2.8,2.3),150,BK); scr=(c+up*.02,1.5,(1,.3,.03)); fa=(c+f*.10+up*.08,6,on)
at=lambda ff,r,u:(c+f*ff+right*r+up*u)
print("hair box",P[T==1].min(0),P[T==1].max(0),"c",c, "body top",P[T==5].max(0))
old=[glow,rim,lf,back,scr,fa,(at(.02,.40,.22),7,on),(at(.05,-.40,.18),6.5,on)]
new=[glow,rim,lf,back,scr,fa,(at(.10,.42,.20),9,on,(1,)),(at(.04,.42,.10),9,cl,(2,)),(at(.10,.42,.0),6,on,(3,4)),(at(.34,-.30,.16),7,on,(1,)),(at(.16,-.42,.02),7,cl,(2,))]
new2=[glow,rim,lf,back,scr,fa,(at(.20,.38,.24),12,on,(1,)),(at(-.02,.44,.12),12,cl,(2,)),(at(.10,.42,.0),6,on,(3,4)),(at(.45,-.20,.20),9,on,(1,)),(at(.22,-.42,.06),12,cl,(2,))]
for n,l in (("k0.png",old),("k1.png",new),("k2.png",new2)): splat(l,n)
sheet(["k0.png","k1.png","k2.png"],"sk3.png")
