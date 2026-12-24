import sys; W='$WORK/lines/'
sys.path.insert(0,W+'work/gfx3')
import numpy as np,shots_lines as L
C=L.Call(128/24)
for t in (3.6,5.25):
    S,k=L.thread(C.line2(t),420); cam=C.view(t); c,hw,A,b,he,on,bn,pg=C.print_(2,t)
    print('t',t,'print3 centre',c.round(3),'right',A[:,0].round(3),'up',A[:,1].round(3),'towards us',A[:,2].round(3),'anchor',C.anchor(2,t).round(3))
    for s,p in zip(S[:,3],S[:,:3]):
        if k[8]-.03<s<k[8]+.75:
            m=p-c; print('  +%.2f'%(s-k[8]),p.round(3),'on the print x %.3f y %.3f, in front by %.3f'%(m@A[:,0],m@A[:,1],m@A[:,2]*np.sign((cam.eye-c)@A[:,2])))
