import numpy as np, sys
from PIL import Image
D=sys.argv[1]; out=sys.argv[2]; ts=[float(t) for t in sys.argv[3].split(',')]; scale=int(sys.argv[4]) if len(sys.argv)>4 else 3
A=np.load(D+'/A_all.npy',mmap_mode='r'); FG=np.load(D+'/FG_all.npy',mmap_mode='r'); BG=np.load(D+'/BG_all.npy',mmap_mode='r')
S2=97; w,h=1470//scale,630//scale; cols=4 if scale>=3 else 2
S=Image.new('RGB',(w*cols,h*((len(ts)+cols-1)//cols)))
for k,t in enumerate(ts):
    i=min(int(round(t*24)),240)-S2
    a=A[i][...,None].astype(np.float32)/255
    o=FG[i].astype(np.float32)+(1-a)*BG[i].astype(np.float32)
    S.paste(Image.fromarray(np.clip(o,0,255).astype('uint8')).resize((w,h)),((k%cols)*w,(k//cols)*h))
S.save(out,quality=90)
