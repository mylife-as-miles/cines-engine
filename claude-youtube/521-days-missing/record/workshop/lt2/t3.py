import sys,os; sys.path.insert(0,os.environ["S"]); from lutq import *
hx=lambda p:"#%02X%02X%02X"%tuple(int(round(v)) for v in p)
for c in ((1.6,.6,.35),(2.0,.8,.45),(2.4,.8,.40),(2.6,1.0,.6),(1.8,.6,.5),(1.3,.5,.55),(.95,.42,.75),(.60,.36,.90),(.36,.36,1.0),(.2,.3,1.0),(3.0,1.3,.7)):
    print(c,hx(fwd(c,-.3)))
