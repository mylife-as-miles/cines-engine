from pc_sk import *
k=np.array([-.66,.75,0.])/np.hypot(.66,.75)*1.28+np.array([0,0,.82]); aim=np.array([-.03,-.02,.05])
def key(W,cone=16.5,bl=.85): return dict(kind="p",at=k,W=W,rgb=(.84,.93,.86),axis=aim-k,cone=math.radians(cone),blend=bl)
amb=dict(kind="amb",E=.10,rgb=(.8,.8,.55))
G=lambda W,rgb,h=.075: dict(kind="p",at=np.array([0,0,Z+h]),W=W,rgb=rgb)
AM=(1.,.30,.03); CO=(.86,.94,1.)
win=(0,0,960,540); fl=dict(floor=1.)
for n,L,disp,card in (("v_dark",[key(131),amb],0.,1.),("v_sig",[key(131),amb,G(1.6,AM)],1.5,1.)):
    t=time.time(); save(strips(960,540,win,L,fl,disp,card,1.12),n+".png"); print(n,time.time()-t)
