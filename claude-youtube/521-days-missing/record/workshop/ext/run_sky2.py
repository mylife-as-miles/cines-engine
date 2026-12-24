import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np, bpy, skyview as sv
from look import fwd
from specs2 import CAMS
sys.path.insert(0,"/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0,"/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"); sys.dont_write_bytecode=True
import house_exterior_mats as mt; SKY=mt.SKY
jobs=[j.split(":") for j in sys.argv[sys.argv.index("--")+1:]]
tiles=[]
W=640
for s,c in jobs:
    loc,aim,lens,sh=CAMS[c]; D=sv.rays(loc,aim,lens,sh,W)
    r=36/lens/1920*1.15
    a=sv.draw(SKY[s],D,r*1920/W if False else r*2)
    o=fwd(np.clip(a,0,20)); l=o@np.array([.2126,.7152,.0722])
    up=D[...,2]>0; print(s,c,"sky mean %.0f p90 %.0f p99 %.0f"%(l[up].mean(),np.percentile(l[up],90),np.percentile(l[up],99)))
    tiles.append(np.clip(o,0,255).astype(np.uint8))
np.save(H+"/sky.npy",np.concatenate([np.concatenate(tiles[i:i+2],1) for i in range(0,len(tiles),2)],0))
