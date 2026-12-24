"""spots.py OUT.jpg STAGE/CAM:ox,oy:ax,ay:bx,by[:w,h] ... : a part of the still picture | the start of its move | the end, three times enlarged"""
import cv2,numpy as np,glob,os,sys
S="$WORK/col/"
def orig(st,c):
    f=[]
    for k in (c,c.replace("_night","").replace("_dawn","")):
        f+=[p for p in glob.glob(f"out/stages/{st}/c*_{k}.png") if ".un" not in p and "back" not in p]
    f.sort(key=lambda p:("color_" not in p,-os.path.getmtime(p))); print(f[0]); return cv2.resize(cv2.imread(f[0]),(1920,1080),interpolation=cv2.INTER_CUBIC)
R=[]
for a in sys.argv[2:]:
    p=a.split(":"); st,cam=p[0].split("/"); xy=[tuple(int(v) for v in q.split(",")) for q in p[1:4]]; w,h=[int(v) for v in p[4].split(",")] if len(p)>4 else (320,200)
    c=lambda i,x,y:cv2.resize(i[max(0,y):y+h,max(0,x):x+w],(960,int(960*h/w)),interpolation=cv2.INTER_CUBIC)
    i=[orig(st,cam)]+[cv2.imread(S+f"cam_{cam}_{u}.png") for u in (0,1)]; R.append(np.hstack([c(i[k],*xy[k]) for k in range(3)]))
cv2.imwrite(sys.argv[1],np.vstack(R),[1,90])
