import sys; sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/gfx3')
import cv2,numpy as np
from gl import GL,finish
from shots_year import *
g=GL(960,540); Y=Year(g,["JUNE"]); im=[]
for r in map(float,sys.argv[2].split(',')):
    k=r*7-4; i=[0]
    def draw(f,t,j):
        e=road(r-1.6,0,3.3)[0]; a=road(r+.2,0,0)[0]; c=Eye(e,a,50); h=math.degrees(math.atan2(*(a-e)[1::-1]))
        Y.draw(f,c,1.,j,i[0],2000.,sky_at(k),(h-70,20.),(),foc=a,ext=10.,haze=.0035,mist=.035,snow=.4); i[0]+=1
    im.append(finish(g.frame(draw,1.,4),1,glow=.08)[...,::-1])
while len(im)%2: im.append(im[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(im[i:i+2]) for i in range(0,len(im),2)]))
