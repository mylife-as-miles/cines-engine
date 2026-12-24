import cv2, numpy as np
O='$WORK/agents/look/t/'
z=np.load('out/stages/lake_town/vigil_night.depth.npz'); k=[f for f in z.files if z[f].ndim==2][0]; d=z[k].astype(np.float32); s=d.shape[1]/1280; print(k,d.shape)
for n,(x,y) in dict(coat=(120,120),suit=(400,60),dark_man=(290,150),red=(600,80),olive=(700,60),jeans=(700,250),grey=(820,60),beige=(880,60),wall_top=(400,380),wall_top_r=(1000,325),grass=(700,300),bush=(220,250),tree=(960,120),tree_far=(1170,150),sky=(1050,60),flower=(560,310),candle=(434,360),lamp=(1000,168),wallbrick=(300,450)).items(): print(n, '%.5f'%d[int(y*s),int(x*s)])
