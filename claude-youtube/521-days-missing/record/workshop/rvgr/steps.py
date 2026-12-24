"""steps.py: what each light state adds, in the r_line_* pictures: mean luma gain, and the share of the frame that gains more than 12 of 255"""
import numpy as np, sys
from PIL import Image
f=lambda n: np.asarray(Image.open(f"r_line_{n}_graded.png").convert("RGB")).astype(float)
W=np.array([.2126,.7152,.0722])
for a,b in (("1100","1101"),("1100","1110"),("1110","1111")):
    d=(f(b)-f(a))@W; print(a,"->",b,"mean +%.1f, share over 12: %.1f %%, over 40: %.1f %%, p99.5 +%.0f"%(d.mean(),(d>12).mean()*100,(d>40).mean()*100,np.percentile(d,99.5)))
ims=[Image.open(f"r_line_{n}_graded.png").convert("RGB") for n in ("1100","1101","1110","1111")]; w,h=ims[0].size
box=tuple(int(v*w/1920) for v in (820,180,1660,652)); c=[i.crop(box).resize((960,540),Image.LANCZOS) for i in ims]
o=Image.new("RGB",(1920,1080)); [o.paste(k,((i%2)*960,(i//2)*540)) for i,k in enumerate(c)]; o.save("z.png")
