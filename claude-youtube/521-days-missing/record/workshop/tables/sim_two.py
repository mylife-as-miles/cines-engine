import sys; sys.path.insert(0,'$WORK/tables')
from sim import *
from PIL import ImageFilter
R='/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/game_table/c2_two.png'
im=np.asarray(Image.open(R).convert('RGB')).astype(float); lin=invert(im)
np.save(S+'two_lin.npy',lin)
rows=open(S+'two_mask.txt').read().split('\n'); m=np.array([[c=='1' for c in r] for r in rows]).astype(np.uint8)*255
m=np.asarray(Image.fromarray(m).resize((960,540),Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))).astype(float)/255
show(lin,S+'sim_a.png')
yy,xx=np.mgrid[0:540,0:960]
def wall(peak, cx, cy, sx, sy, rgb): return peak*np.exp(-((xx-cx)/sx)**2-((yy-cy)/sy)**2)[...,None]*np.array(rgb)
for f,nm in ((2**.6,'sim_b.png'),(2**.75,'sim_c.png')):
    w=wall(1,330,90,330,170,(.006,.024,.060))+wall(1,820,60,260,170,(.004,.026,.030))+np.array([.0015,.005,.010])
    show(lin*f+m[...,None]*w,S+nm)
