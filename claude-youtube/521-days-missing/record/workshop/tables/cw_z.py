import sys; sys.path.insert(0,'$WORK/tables')
from col import *
import numpy as np
a=np.load(sys.argv[1]); ev=float(sys.argv[2]); H,W=a.shape[:2]
d=look(a.reshape(-1,3),ev).reshape(H,W,3); l=d@np.array((.2126,.7152,.0722))
def z(n,x0,y0,x1,y1):
    s=(slice(int(y0*H),int(y1*H)),slice(int(x0*W),int(x1*W))); r=a[s].reshape(-1,3); sat=(r[:,1]/np.maximum(r[:,0],1e-6)); let=sat>.55; o='%-12s'%n
    for k,m in(('letters',let),('wall',~let)):
        if m.sum()>5: v=r[m].mean(0); c=look(v,ev); o+=' | %s n%d mean lin %s -> rgb %s luma %.0f'%(k,m.sum(),v.round(3),c.round().astype(int),c@np.array((.2126,.7152,.0722)))
    print(o)
z('date left',.07,.07,.30,.17); z('date mid',.30,.10,.50,.20); z('date right',.50,.13,.70,.26)
z('line2',.07,.22,.49,.33); z('line3 left',.07,.3,.35,.38); z('line3 right',.45,.33,.70,.42); z('line4 left',.07,.38,.35,.45); z('line4 right',.45,.40,.70,.47); z('wall right',.705,.2,.745,.46)
