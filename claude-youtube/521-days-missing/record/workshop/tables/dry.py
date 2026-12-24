"""Build a stage and run its camera hook without rendering (syntax and node check only)."""
import sys, os, importlib
R='/home/user/cines-engine/claude-youtube/521-days-missing/scenes'
for p in (R+'/../../noir-kit',R,R+'/stages'): sys.path.insert(0,os.path.abspath(p))
import bpy, setkit as sk
sys.dont_write_bytecode=True
stage,cams=sys.argv[sys.argv.index('--')+1:][:2]
sk.reset(); sk.render=lambda *a,**k: print('DRY render',a,k)
m=importlib.import_module(stage); m.build(cast=False)
for n in cams.split(','):
    c=m.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type=='CAMERA']: bpy.data.objects.remove(o)
    cam=sk.camera(c['loc'],c['aim'],lens=c.get('lens',35),focus=c.get('focus'),fstop=c.get('fstop',4.0)); cam['stage_camera']=n
    sk.render('/tmp/none.png',24,(960,540),exposure=-1)
    if os.environ.get('M_EACH'): os.environ['M_SUF']='_'+n; exec(open(sys.argv[-1]).read())
bad=[(mt.name,l.from_node.name,l.to_node.name) for mt in bpy.data.materials if mt.node_tree for l in mt.node_tree.links if not l.is_valid]
print('invalid links',bad)
if len(sys.argv[sys.argv.index('--')+1:])>2 and not os.environ.get('M_EACH'): exec(open(sys.argv[-1]).read())
