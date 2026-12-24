# small tests of my two stages, without the render lock:  t.py -- <stage> <cam> <out.png> --res WxH --spp N
import importlib, os, subprocess, sys, time
R = '/home/user/cines-engine/claude-youtube/521-days-missing'
for p in (R + '/../noir-kit', R + '/scenes', R + '/scenes/stages'):
    sys.path.insert(0, p)
import bpy
import setkit as sk
GRADE = ("curves=r='0/0.010 0.25/0.232 0.5/0.518 0.78/0.822 1/0.995':g='0/0.014 0.25/0.236 0.5/0.505 0.78/0.795 1/0.980':"
         "b='0/0.032 0.25/0.250 0.5/0.492 0.78/0.755 1/0.945',"
         "eq=saturation=1.16,format=rgb24,vignette=angle=PI/5.6,noise=alls=4:allf=u")
a = sys.argv[sys.argv.index('--') + 1:]
stage, n, out = a[:3]
opt = lambda k, d: a[a.index(k) + 1] if k in a else d
res = tuple(int(v) for v in opt('--res', '640x360').split('x'))
spp = int(opt('--spp', 12))
t = time.time()
sk.reset()
mod = importlib.import_module(stage)
mod.build()
print(f'BUILD {time.time() - t:.1f} s', sum(len(o.data.vertices) for o in bpy.data.objects if o.type == 'MESH'), 'vertices', flush=True)
sc = bpy.context.scene
sc.render.threads_mode, sc.render.threads = 'FIXED', 4
c = mod.CAMERAS[n]
f = c.get('focus')
f = f if f and f in bpy.data.objects else None
cam = sk.camera(c['loc'], c['aim'], lens=c.get('lens', 35), focus=f, fstop=c.get('fstop', 4.0), **({'clip_end': c['clip_end']} if 'clip_end' in c else {}))
cam['stage_camera'] = n
sk.render(out, spp, res, exposure=c.get('exposure', getattr(mod, 'EXPOSURE', 0.0)))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', out, '-vf', GRADE, out.replace('.png', '_graded.png')], check=True)
import resource
print(f'TOTAL {time.time() - t:.1f} s, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB', flush=True)
