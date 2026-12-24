"""The same pieces as gfx3/render.py makes for a whole shot, in another order: order.py SHOT 60,72,84 (run from the project root; safe to run again).
gfx3/render.py SHOT afterwards finds them, makes what is missing, joins and counts."""
import sys,time,json; from pathlib import Path
P=Path('/home/user/cines-engine/claude-youtube/521-days-missing'); sys.path.insert(0,str(P/'gfx3'))
from render import encode,signature,MODULES,ROOT,GL,FPS,finish
assert ROOT==P
try: open('/proc/self/autogroup','w').write('3')
except OSError: pass
shot_id=sys.argv[1]; order=[int(q) for q in sys.argv[2].split(',')]; n={s['id']:s for s in json.loads((ROOT/'design/edit/EDL_v2.json').read_text())['shots']}[shot_id]['frames']; w,h,sub=1920,1080,6
t0=time.time(); g=GL(w,h); shot=__import__(MODULES[shot_id]).make(shot_id,g,n/FPS); sig=signature(shot_id); print(f'ready {time.time()-t0:.1f}s, {n} frames, signature {sig}',flush=True)
def one(f): r=shot(f/FPS,sub); im=r['img'] if 'img' in r else finish(r['hdr'],f,**r.get('finish',{})); return r['over'](im) if r.get('over') else im
parts=ROOT/'out/gfx3/.parts'/shot_id/f'{w}x{h}_{sub}_{n}_{sig}'; parts.mkdir(parents=True,exist_ok=True)
for f in order:
    assert f%12==0 and f<n; p=parts/f'{f:04d}.mp4'
    if p.exists(): print(f'{f} is there',flush=True); continue
    t1=time.time(); k=min(f+12,n); tmp=p.with_suffix('.tmp.mp4'); encode(tmp,(one(x) for x in range(f,k)),w,h); tmp.rename(p); print(f'{shot_id} {f}-{k-1} {(time.time()-t1)/(k-f):.1f}s a frame, {time.strftime("%H:%M",time.gmtime())}',flush=True)
print('done',f'{time.time()-t0:.0f}s',flush=True)
