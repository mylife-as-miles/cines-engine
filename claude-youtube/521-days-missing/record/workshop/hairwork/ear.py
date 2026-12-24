import bpy,sys,numpy as np
sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast')
import hair,design as D
cid,pose=sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=f'/home/user/BeyondEngine/Projects/521-cast/{cid}-{pose}.blend')
b=bpy.data.objects[cid+'_Fitted_body'];print('keys',b.data.shape_keys,'users',b.data.users)
h=hair.Head(cid,bpy.data.objects[cid+'_rig'],b);sk=hair.Skin(h)
mm=h.mm;off=np.linalg.norm(mm,axis=1)-sk.radius(mm);a,e=D.angles(mm);a=np.degrees(a);
r=(np.abs(a)>70)&(np.abs(a)<125)&(mm[:,1]>-60)&(mm[:,1]<35)&(np.linalg.norm(mm,axis=1)<130)
for lo in (3,6,10,15,20): 
    q=r&(off>lo);print(lo,q.sum(),mm[q].min(0).round(),mm[q].max(0).round()) if q.any() else 0
print('neg',(r&(off<-3)).sum())
