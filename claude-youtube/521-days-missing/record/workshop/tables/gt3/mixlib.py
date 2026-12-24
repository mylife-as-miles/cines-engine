"""Mix kept light layers with numpy only (AgX by table), then the film's grade by ffmpeg. No Blender."""
import sys, os, subprocess, re, types
import numpy as np
from PIL import Image, ImageDraw
D='$WORK/tables/'
sys.path.insert(0,D)
import col
R='/home/user/cines-engine/claude-youtube/521-days-missing/'
src=open(R+'scenes/shoot.py').read(); ns={}
exec(src[src.index("\nGRADE = (")+1:src.index("\nCOLD_GRADE = ")],ns); GRADE=ns['GRADE']
sys.modules.setdefault('bpy',types.ModuleType('bpy'))
sys.path.insert(0,R+'scenes/stages')
import light_layers as LL
def view(lin,ev): return (col.look(np.maximum(lin,0),ev,col.RAW)/255.0).astype(np.float32)
def develop(L,gains,ev=0.0,signal=None,cold=((9,.05),(38,.05),(130,.05)),glow=((5,0.30),(18,0.16),(60,0.10),(170,0.06)),tint=(0.10,0.30,0.72)):
    first=next(iter(L.values())); lin=np.zeros(first.shape,np.float32)
    for n,g in gains.items():
        if n in L: lin+=L[n].astype(np.float32)*np.asarray(g,np.float32)
    if cold: lin=lin+LL.bloom(lin,cold)-lin*sum(w for _,w in cold)
    d=view(lin,ev)
    if signal:
        s=np.zeros(first.shape[:2],np.float32)
        for n,g in signal.items(): s+=L[n][...,0].astype(np.float32)*g
        s*=2.0**ev; s=s+LL.bloom(np.minimum(s,3.0),glow); d=LL.lay_signal(d,s,tint)
    return d
def graded(d,path):
    Image.fromarray(np.clip(d*255+0.5,0,255).astype(np.uint8)).save(path+'.raw.png')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',path+'.raw.png','-vf',GRADE,path],check=True); os.unlink(path+'.raw.png')
    a=np.asarray(Image.open(path).convert('RGB')).astype(float); l=a@[.2126,.7152,.0722]
    print(os.path.basename(path),'mean %.0f med %.0f p90 %.0f p99 %.0f'%(l.mean(),np.median(l),np.percentile(l,90),np.percentile(l,99)))
    return a
def sheet(paths,out,cols=2,w=800):
    ims=[Image.open(p).convert('RGB') for p in paths]; h=int(w*ims[0].height/ims[0].width); rows=-(-len(ims)//cols)
    S=Image.new('RGB',(cols*w,rows*h))
    for i,im in enumerate(ims): S.paste(im.resize((w,h),Image.LANCZOS),((i%cols)*w,(i//cols)*h)); ImageDraw.Draw(S).text(((i%cols)*w+6,(i//cols)*h+4),os.path.basename(paths[i]),fill=(255,255,0))
    S.save(out)
