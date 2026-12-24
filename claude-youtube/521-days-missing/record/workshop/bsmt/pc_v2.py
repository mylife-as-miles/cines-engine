from pc_sk import *
k=np.array([-.66,.75,0.])/np.hypot(.66,.75)*1.28+np.array([0,0,.82]); aim=np.array([-.03,-.02,.05])
def key(W,cone=16.5,bl=.85): return dict(kind="p",at=k,W=W,rgb=(.84,.93,.86),axis=aim-k,cone=math.radians(cone),blend=bl)
amb=dict(kind="amb",E=.10,rgb=(.8,.8,.55)); G=lambda W,rgb,h=.075: dict(kind="p",at=np.array([0,0,Z+h]),W=W,rgb=rgb); AM=(1.,.30,.03)
save(strips(2560,1440,(420,760,1220,1160),[key(131),amb],dict(floor=1.),0.,1.,1.12,rows=80),"w1.png",grade=False)
