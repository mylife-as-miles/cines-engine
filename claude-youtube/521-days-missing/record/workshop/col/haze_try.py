import sys,json,numpy as np,cv2
im0=cv2.imread(sys.argv[1]).astype(np.float32); h,w=im0.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); out=[im0[130:900,1240:1700]]
for a in sys.argv[3:]:
    im=im0.copy()
    for t in json.loads(a):
        x0,y0,x1,y1=t["box"]; f=t.get("soft",12); lin=(im/255)**2.2; row=np.zeros((h,3),np.float32); r=t.get("win",60)
        for q in range(y0,y1): row[q]=np.percentile(lin[max(0,q-r):q+r,x0:x1].reshape(-1,3)[::7],4,axis=0)
        row[:y0],row[y1:]=row[y0],row[y1-1]; row=cv2.GaussianBlur(row,(1,0),0,sigmaX=1,sigmaY=r*.7) if False else cv2.GaussianBlur(row.reshape(h,1,3),(1,2*int(r*1.4)+1),sigmaX=.1,sigmaY=r*.7).reshape(h,3)
        k=np.clip(np.minimum(np.minimum(xx-x0,x1-xx),np.minimum(yy-y0,y1-yy))/f+1,0,1)[...,None]
        lin=lin*(1-k)+k*np.maximum(lin-t["haze"]*row[:,None],0)*np.float32(np.broadcast_to(t.get("gain",1),3))[::-1]; im=np.clip(lin,0,1)**(1/2.2)*255
    out.append(im[130:900,1240:1700])
cv2.imwrite(sys.argv[2],np.hstack(out))
