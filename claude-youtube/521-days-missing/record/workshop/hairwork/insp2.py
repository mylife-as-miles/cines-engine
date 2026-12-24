import bpy,sys,numpy as np
sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast')
f=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
cid=f.split('/')[-1].split('-')[0]
arm=bpy.data.objects[cid+'_rig'];b=bpy.data.objects[cid+'_Fitted_body']
print('objs',[o.name for o in bpy.data.objects if o.name.startswith(cid+'_')])
mw=np.array(arm.matrix_world)
Rh=np.array(arm.matrix_world@arm.data.bones['head'].matrix_local);print('rest head',Rh.round(4).tolist())
co=np.empty(len(b.data.vertices)*3,np.float32);b.data.vertices.foreach_get('co',co);co=co.reshape(-1,3);co=co@np.array(b.matrix_world)[:3,:3].T+np.array(b.matrix_world)[:3,3]
print('body bbox',co.min(0),co.max(0))
print('mods',[(m.name,m.type) for m in b.modifiers],b.matrix_world)
# landmarks from the editor
import glob
g=glob.glob('/home/user/BeyondEngine/Projects/521-cast/hair/%s-*.strands.bin'%cid)[0]
raw=open(g,'rb').read();h=np.frombuffer(raw,'<u4',5);F=np.frombuffer(raw[20:],'<f4');L=F[-12:].reshape(4,3)
L=np.stack([L[:,0],-L[:,2],L[:,1]],1)
d=np.linalg.norm(co[None]-L[:,None],axis=2);print('landmark nearest vertex dist',d.min(1), 'z offset', co[d.argmin(1)]-L)
lo=co-mw[:3,3]
d=np.linalg.norm(lo[None]-L[:,None],axis=2);print('arm-local landmark dist',d.min(1))
