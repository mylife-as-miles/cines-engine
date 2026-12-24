"""hs.py: the household phone's graded colours in the line states"""
import numpy as np
from PIL import Image
for n in ("1100","1101","1110","1111"):
    a=np.asarray(Image.open(f"r_line_{n}_graded.png").convert("RGB")).astype(int); k=a.shape[1]/1920
    print(n,{s:a[int(y*k)-1:int(y*k)+2,int(x*k)-1:int(x*k)+2].reshape(-1,3).mean(0).astype(int).tolist() for s,x,y in (("body top",1230,295),("body low",1252,370),("base left",1190,435),("base front",1240,450),("base right",1290,440),("reflection",1235,600))})
