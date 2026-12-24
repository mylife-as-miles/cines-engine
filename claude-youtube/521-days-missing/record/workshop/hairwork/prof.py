import bpy,sys,numpy as np
sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast')
import hair
cid,pose=sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=f'/home/user/BeyondEngine/Projects/521-cast/hair/test/{cid}-{pose}.blend')
sp=hair.haircut(cid);h=hair.Head(cid,bpy.data.objects[cid+"_rig"],bpy.data.objects[cid+"_Fitted_body"])
mm=h.mm
m=(np.abs(mm[:,0])<1.2)&(mm[:,2]>40)&(mm[:,1]<20)&(mm[:,1]>-170)
q=mm[m];q=q[np.argsort(-q[:,1])]
last=99
for p in q:
    if last-p[1]>2.5: print(p.round(1));last=p[1]
