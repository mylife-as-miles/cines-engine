import sys, json, numpy as np, cv2, time
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/tools"); import dolly as d
z,ob,meta=d.load("/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/basement_room","call_wide"); mv={"arc":3.5,"dolly":6,"hold":[.42,.62]}
s=d.Dolly.__new__(d.Dolly); W=s.place(z,meta,mv); px=s.px; print("px",px,"zp",s.zp)
ch,cv=d.cuts(W,px); near,fr=d.sides(W,ch,cv); g=fr*px; print("gaps",[int((g>=t).sum()) for t in (1,4,10,16,20,40,80)])
m=g>=20; dd,lab,fy,fx=d.nearest(m); at=m.astype(np.uint8); gx,gy=d.slopes(W,ch,cv,at)
wh,_,ok,_=d.hidden(W,np.zeros(W.shape+(3,),np.float32),dd,lab,fy,fx,fr,gx,gy,12,1.3*d.SS*px,.45/px); print("ok",int(ok.sum()))
n,lab,st,_=cv2.connectedComponentsWithStats(cv2.dilate(ok,np.ones((15,15),np.uint8)),connectivity=8)
for i in np.argsort(-st[1:,4])[:6]+1:
    k=(lab==i)&(ok>0); print(i,int(k.sum()),st[i][:4],"near",np.percentile(1/W[k],[3,50,97]).round(2),"far",np.percentile(1/wh[k],[4,50,96]).round(2))
v=(np.clip(np.log(np.clip(1/W,1,60))/np.log(60),0,1)*255).astype(np.uint8); v=cv2.applyColorMap(255-v,cv2.COLORMAP_TURBO); v[cv2.dilate(m.astype(np.uint8),np.ones((9,9)))>0]=(255,255,255)
r=cv2.imread("/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/basement_room/color_call_wide.png"); cv2.imwrite("$WORK/col/gaps.jpg",np.hstack([cv2.resize(r,(960,540)),cv2.resize(v,(960,540),interpolation=cv2.INTER_AREA)]))
