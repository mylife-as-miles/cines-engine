import math,cv2,numpy as np
def cam(loc,aim,lens,sy=0.):
    f=np.array(aim,float)-np.array(loc,float); f/=np.linalg.norm(f); r=np.cross(f,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,f); return dict(c=np.array(loc,float),f=f,r=r,u=u,tx=18/lens,sy=sy)
def uv(k,P):
    q=np.asarray(P,float)-k['c']; z=q@k['f']; x=q@k['r']/z/k['tx']; y=q@k['u']/z/(k['tx']*9/16); return np.stack([.5+.5*x,.5-.5*y+k['sy']*16/9],-1),z
def behind(yaw,d,h): a=math.radians(yaw-46); return (math.sin(a)*d,-math.cos(a)*d,h)
a=math.radians(133.5)
C=dict(B=cam(behind(210,4.4,.95),(-.42,-.2,.93),35), K=cam((.34,2.72,1.15),(.035,-.10,.93),64), C=cam((2.40,-2.58,1.14),(2.40+4*math.cos(a),-2.58+4*math.sin(a),1.14),28.5,-.034))
PTS=dict(B=[(x,-2.1,z) for x in(-1.95,-1.15) for z in (1.80,2.16)]+[(-2.9,-2.1,0),(-2.9,-2.1,2.34),(0,0,0),(0,0,.8)],
 K=[(x,-2.6,z) for x in(-1.13,-.47) for z in (1.06,2.02)]+[(-.562,-.194,.657),(.638,-.194,.657),(-.562,-.994,.657),(.638,-.994,.657),(-2.15,-1.98,.9),(.98,-1.98,.9),(.12,-.33,.99)],
 C=[(1.02,-.86,.67),(-2.1,-1.42,.67),(2.3,-1.42,.67),(2.3,-.22,.67),(-2.1,-.22,.67),(-2.62,2.4,.86),(3.18,2.4,2.34),(3.18,2.4,.86),(-3.3,2.4,0),(-3.3,2.4,2.95),(0,0,1.1),(-.74,.2,1.6),(.92,1.8,1.6)])
FN=dict(B="out/stages/basement_room/color_call_graded.png",K="out/stages/gamer_room/final_parent_call_graded.png",C="out/stages/call_room/c3_wide_graded.png")
if __name__=="__main__":
    im=[]
    for k in "KBC":
        A=cv2.imread(FN[k]); A=cv2.resize(A,(960,540),interpolation=cv2.INTER_AREA); p,z=uv(C[k],PTS[k])
        for (x,y),d,i in zip(p,z,range(99)):
            if d>0: q=(int(x*960),int(y*540)); cv2.circle(A,q,5,(0,0,255),1); cv2.circle(A,q,1,(255,255,255),-1); cv2.putText(A,str(i),(q[0]+6,q[1]-4),0,.45,(255,255,255),1)
        im.append(A)
    cv2.imwrite('$WORK/lines/c.png',np.vstack([np.hstack(im[:2]),np.hstack([im[2],im[2]*0])]))
