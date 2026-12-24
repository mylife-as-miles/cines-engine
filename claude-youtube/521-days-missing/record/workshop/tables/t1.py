import sys; sys.path.insert(0,'$WORK/tables')
from col import *
for v in (.005,.01,.02,.05,.1,.18,.3,.5,1,2): print(v, look([v]*3).round(), round(float(luma(look([v]*3))),1))
print('signal'); 
for k in (.1,.2,.35,.5,.8,1.2,2,4): print(k, look(np.array([1,.3,.03])*k).round())
