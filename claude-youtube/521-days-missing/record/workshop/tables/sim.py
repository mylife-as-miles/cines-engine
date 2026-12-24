"""Invert a raw preview to linear light, change it, and put it through the same display transform and grade again."""
import sys, subprocess, numpy as np, re
S='$WORK/tables/'
sys.path.insert(0,S)
from PIL import Image
from col import look, RAW, luma
SH=open('/home/user/cines-engine/claude-youtube/521-days-missing/scenes/shoot.py').read()
ns={}; i=SH.index('\nGRADE = ('); exec(SH[i:SH.index('\nCOLD_GRADE')],ns); GRADE=ns['GRADE']
def invert(img, it=60):
    """img float HxWx3 0..255 (raw AgX) -> linear scene colour times exposure"""
    y=img.reshape(-1,3)
    g=2.0**np.linspace(-13,5,400); gl=look(np.stack([g]*3,-1),0,RAW)
    x=np.stack([np.interp(y[:,c],gl[:,c],np.log2(g)) for c in range(3)],-1)
    for k in range(it):
        r=y-look(2.0**x,0,RAW); h=0.05
        # diagonal quasi-Newton with a slope from the grey axis
        s=np.stack([np.interp(x[:,c],np.log2(g),np.gradient(gl[:,c],np.log2(g))) for c in range(3)],-1)
        x=np.clip(x+0.6*r/np.maximum(s,4.0),-13,5)
    err=np.abs(y-look(2.0**x,0,RAW)).mean()
    print('invert error',err.round(2))
    return (2.0**x).reshape(img.shape)
def show(lin, out):
    d=np.concatenate([look(r,0,RAW) for r in np.array_split(lin.reshape(-1,3),20)]).reshape(lin.shape)
    Image.fromarray(np.clip(d+.5,0,255).astype(np.uint8)).save(S+'sim_raw.png')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',S+'sim_raw.png','-vf',GRADE,out],check=True)
    a=np.asarray(Image.open(out).convert('RGB')).astype(float); L=luma(a); c=a.max(-1)-a.min(-1)
    print(out.split('/')[-1],'mean %.0f p90 %.0f p99 %.0f chroma %.0f/%.0f'%(L.mean(),np.percentile(L,90),np.percentile(L,99),c.mean(),np.percentile(c,90)))
    return a
