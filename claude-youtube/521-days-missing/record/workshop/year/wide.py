import sys; sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/gfx3')
import cv2,numpy as np
from gl import GL,finish
from shots_year import *
g=GL(960,540); Y=Year(g,["521"]); im=[]
look=np.array([.02,.06,.34,.10,.17,.66,.66,.30,.62,2.1,.95,.34,4.8,3.2,1.7])
for AZ,r,z,tz,fov,sa,el,back,cap in [(207,39,20,6.4,50,52,15,5,8.8),(200,40,18,6.2,48,70,14,6,8.8)]:
    i=[0]
    def draw(f,t,j):
        a=math.radians(AZ); e=np.array([r*math.cos(a),r*math.sin(a),z]); n=np.array([math.cos(a),math.sin(a),0]); x=np.cross(Z,n); c=Eye(e,np.array([0,0,tz])-n*0,fov)
        sg=[dict(w="521",o=np.array([0,0,WATER+.1])-n*back,x=x,u=Z,n=n,s=cap,p=1.,face=(1.,.94,.82),side=(.10,.06,.30),emis=.45)]
        Y.draw(f,c,t,j,i[0],2000.,look,(AZ+sa,el),sg,foc=np.array([0,0,3.]),ext=27.,haze=.0016,mist=.02,snow=.42,fill=1.1,soft=2.4,gloss=.06,body=(.012,.040,.15),light=1.55,run=(-20.,1.,1.),flakes=dict(amount=.25,ssize=.05,n=3000,softC=(1.4,1.1,.8))); i[0]+=1
    im.append(finish(g.frame(draw,4.,4),1,glow=.10)[...,::-1])
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(im[i:i+2]) for i in range(0,len(im),2)]))
