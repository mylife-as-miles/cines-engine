"""One Blender session: build the table, render some cameras small with every light layer kept.  test.py -- cams WxH spp dir"""
import sys, os, time
R='/home/user/cines-engine/claude-youtube/521-days-missing/scenes'
for p in (R+'/../../noir-kit',R,R+'/stages'): sys.path.insert(0,os.path.abspath(p))
sys.dont_write_bytecode=True
import bpy, setkit as sk
a=sys.argv[sys.argv.index('--')+1:]; cams,res,spp,out=a[0].split(','),tuple(int(v) for v in a[1].split('x')),int(a[2]),a[3]
os.environ['LAYERS_DIR']=out; os.environ['LAYERS_TMP']=out; os.environ['GT_SPP']='1'; os.makedirs(out,exist_ok=True)
t=time.time(); sk.reset(); import game_table as g; g.build(); print('BUILD %.1f'%(time.time()-t),flush=True)
bad=[(m.name,l.from_node.name,l.to_node.name) for m in bpy.data.materials if m.node_tree for l in m.node_tree.links if not l.is_valid]
if bad: print('INVALID LINKS',bad)
g.mix=lambda *a,**k: None
sc=bpy.context.scene; sc.render.threads_mode='FIXED'; sc.render.threads=4
for n in cams:
    c=g.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type=='CAMERA']: bpy.data.objects.remove(o)
    cam=sk.camera(c['loc'],c['aim'],lens=c['lens'],focus=c['focus'],fstop=c['fstop'],clip_end=c['clip_end']); cam['stage_camera']=n
    t=time.time(); sk.render(out+'/x.png',spp,res); print('CAM %s %.1f s'%(n,time.time()-t),flush=True)
