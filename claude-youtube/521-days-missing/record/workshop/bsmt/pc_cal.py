from pc_sk import *
# the phone_dark frame's own key on flat wool: what the sketch makes of it, against the render's raw 113,87,36 near the phone
at=np.array([.66,.75,0.])/np.hypot(.66,.75)*1.28+np.array([0,0,.82+0.]); at[0]*=-1
L=[dict(kind="p",at=at,W=175,rgb=(.84,.93,.86)),dict(kind="amb",E=.10,rgb=(.8,.8,.55))]
t=time.time(); a=frame(1920,1080,(560,640,760,740),L,dict(floor=.1),0.); print("s",time.time()-t); m=a[:60].mean((0,1)); print("radiance",m.round(4))
for g in (.6,.7,.8,.9,1.,1.15): v=ll.view(np.tile((m*g).astype(np.float32),(2,2,1)),-.6)[0,0]*255; print(g,v.round(0))
