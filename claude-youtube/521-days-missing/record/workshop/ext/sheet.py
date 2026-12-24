import sys
from PIL import Image, ImageDraw
import numpy as np
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
fs = sys.argv[4:]
h = w*9//16
rows = -(-len(fs)//cols)
S = Image.new("RGB",(cols*w, rows*(h+16)))
d = ImageDraw.Draw(S)
for i,f in enumerate(fs):
    im = Image.open(f).convert("RGB"); a=np.asarray(im).astype(float)
    l = a@[.2126,.7152,.0722]
    mx,mn=a.max(2),a.min(2); sat=((mx-mn)/np.maximum(mx,1)).mean()
    x,y=(i%cols)*w,(i//cols)*(h+16)
    S.paste(im.resize((w,h),Image.LANCZOS),(x,y+16))
    t=f"{f.split('/')[-1][:40]} m{l.mean():.0f} p90 {np.percentile(l,90):.0f} p99 {np.percentile(l,99):.0f} s{sat:.2f}"
    d.text((x+4,y+2),t,fill=(255,255,255)); print(t)
S.save(out)
