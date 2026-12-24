import bpy, numpy as np, sys, re
sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages'); sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/scenes')
import importlib.util
src=open('/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/gamer_room_mats.py').read()
ns={}; exec(src[src.index('SPOTS = ('):src.index('def soft_picture')],ns)
W,H=704,396; x=(np.arange(W)+.5)/W*.70-.35; y=(np.arange(H)+.5)/H*.394-.197; X,Y=np.meshgrid(x,y)
t=np.clip(X*.95/.70-Y*.28/.394+.5,0,1)[...,None]; a,b=[np.array(c) for c in ns['PICTURE']]; c=a*(1-t)+b*t
for (cx,cy,r),k,g in ns['SPOTS']:
    d=np.hypot(X-cx,Y-cy); q=np.clip((d-r*1.55)/(r*.35-r*1.55),0,1); q=q*q*(3-2*q); c=c+(q*g)[...,None]*np.array(k)
print('mean lin',c.mean((0,1)).round(3),'lum',(c@np.array([.2126,.7152,.0722])).mean().round(3),'was 1.6')
sc=bpy.context.scene; v=sc.view_settings; v.view_transform='AgX'; v.look='AgX - Base Contrast'; v.exposure=-1.2
im=bpy.data.images.new('t',W,H,float_buffer=True); px=np.ones((H,W,4),np.float32); px[...,:3]=c; im.pixels.foreach_set(px.ravel())
sc.render.image_settings.file_format='PNG'; im.save_render(sys.argv[-1],scene=sc)
