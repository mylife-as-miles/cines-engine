import sys,os; sys.path.insert(0,os.environ["S"])
from sw import *
its=[]
for c in ((1,.70,.36),(1,.60,.22),(1,.52,.14),(1,.46,.10)):
    for k in (4,8,15,30,60): its.append((f"{c} x{k}",tuple(np.array(c)*k)))
show(its,-0.75)
