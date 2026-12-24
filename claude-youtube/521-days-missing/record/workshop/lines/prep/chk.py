import sys,time; W='$WORK/lines/'
sys.path.insert(0,W+'work/gfx3')
import numpy as np,cv2,gl as G,shots_lines as L
cv2.setNumThreads(1); o=[]
for r in L.ROOMS:
    t=time.process_time(); A=cv2.resize(cv2.imread(str(L.STAGES/r['file'])),(960,540),interpolation=cv2.INTER_AREA); q=L.cut(r); t1=time.process_time()
    rgb=A[...,::-1]; li=L.undo(rgb); b=G.finish(li.copy(),1,grain=0,vig=0,glow=0.); d=np.abs(b.astype(int)-rgb.astype(int)); b2=G.finish(li*.93,1,grain=0,vig=0,glow=.11); d2=(b2.astype(int)-rgb.astype(int))
    print(r['name'],'cut %.1fs'%(t1-t),'back without glow: mean %.2f max %d | with glow: mean %.2f, 99%% %.0f'%(d.mean(),d.max(),d2.mean(),np.percentile(np.abs(d2),99)),'mean luma %.1f'%(rgb@np.array([.2126,.7152,.0722])).mean())
    m=q[...,3:6].astype(float)/255; tint=np.array([[60,60,255],[60,255,60],[255,120,60]]); v=A*.35; 
    for k in range(3): v=np.where(m[...,k:k+1]>.5,A*.75+tint[k]*.25,v)
    o.append(np.hstack([v.astype(np.uint8),q[...,:3]]))
cv2.imwrite(W+'c.png',np.vstack(o)); h=L.houses(); print('houses',h.shape,h.max(),h.mean()); cv2.imwrite(W+'h.png',(np.clip(h[::-1,:,::-1]*2.5,0,1)**.45*255).astype(np.uint8))
