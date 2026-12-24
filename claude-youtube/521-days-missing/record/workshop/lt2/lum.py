"""lum.py tag n : graded mean/median/p90/p99 of every state"""
import os,re,subprocess,sys
import numpy as np
from PIL import Image
S=os.environ["S"]+"/y/"; RT=os.environ["ROOT"]; t,n=sys.argv[1],int(sys.argv[2])
GR = eval(re.search(r"^GRADE = (\(.*?\))$", open(RT + "/scenes/shoot.py").read(), re.S | re.M).group(1))
o=[]
for k in range(n):
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",f"{S}{t}_s{k:02d}.png","-vf",GR,S+"_l.png"],check=True)
    a=np.asarray(Image.open(S+"_l.png").convert("RGB")).astype(float)@np.array([.2126,.7152,.0722])
    o.append("%d/%d/%d/%d"%(a.mean(),np.median(a),np.percentile(a,90),np.percentile(a,99)))
os.remove(S+"_l.png"); print(t," ".join(o))
