from pc_sk import *
k=np.array([-.846,.961,.82]); aim=np.array([-.03,-.02,.05])
def key(W,cone=16.5,bl=.85): return dict(kind="p",at=k,W=W,rgb=(.84,.93,.86),axis=aim-k,cone=math.radians(cone),blend=bl)
amb=dict(kind="amb",E=.10,rgb=(.8,.8,.55)); fl=dict(floor=1.); W,HH=640,360; win=(0,0,W,HH)
G=lambda s:dict(kind="p",at=np.array([0,0,Z+bc.GLYPH]),W=bc.SPILL[s][0],rgb=bc.SPILL[s][1])
for s in ("dark","on","signal"):
    save(strips(W,HH,win,[key(131),amb]+([G(s)] if s!="dark" else []),fl,0. if s=="dark" else 1.5,1.,1.12),"x_"+s+".png")
