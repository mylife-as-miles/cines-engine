import sys, types, math, random
sys.modules['bpy']=types.ModuleType('bpy'); bm=types.ModuleType('bmesh'); sys.modules['bmesh']=bm
mu=types.ModuleType('mathutils'); mu.Matrix=object; mu.Vector=object; sys.modules['mathutils']=mu
bv=types.ModuleType('mathutils.bvhtree'); bv.BVHTree=object; sys.modules['mathutils.bvhtree']=bv
sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages')
import evidence_table_paper as pp
f=pp.sheet_shape(0.21,0.297,3,corners=(0,0.0028,0,0),wave=0.0,cockle=0.0015,cockle_wl=0.08,folds=0.0003)
import numpy as np
xs=np.linspace(-0.105,0.105,71); ys=np.linspace(-0.1485,0.1485,100)
Z=np.array([[f(x,y) for x in xs] for y in ys])*1000
print('mm: min %.2f max %.2f mean %.2f p90 %.2f'%(Z.min(),Z.max(),Z.mean(),np.percentile(Z,90)))
edge=np.concatenate([Z[0],Z[-1],Z[:,0],Z[:,-1]]); print('edge mm max %.2f mean %.2f'%(edge.max(),edge.mean()))
print('frac touching (<0.05mm): %.2f'%((Z<0.05).mean()))
# slope
gy,gx=np.gradient(Z/1000, ys, xs); print('max slope deg %.1f'%(np.degrees(np.arctan(np.hypot(gx,gy))).max()))
