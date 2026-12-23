# The joined film: length, black or frozen places, and one frame of every shot on two sheets.
# <gfx python> tools/build/film_check.py FILM.mp4 SHEET.jpg design/edit/EDL_v2.json
import cv2, json, sys, numpy as np, subprocess
f=sys.argv[1]; out=sys.argv[2]; e=json.load(open(sys.argv[3])); fps=24
c=cv2.VideoCapture(f); n=int(c.get(7)); print("frames",n,"size",int(c.get(3)),int(c.get(4)),"fps",c.get(5)); W,H=320,180
want={}; 
for s in e["shots"]:
    a=round(s["start"]*fps); k=s["frames"]; want[a+int(k*.62)]=s["id"]
got={}; means=[]; prev=None; still=0; stills=[]; i=0
while True:
    ok,im=c.read()
    if not ok: break
    g=cv2.resize(im,(160,90),interpolation=cv2.INTER_AREA).astype(np.float32); means.append(g.mean())
    if prev is not None:
        d=np.abs(g-prev).mean(); still=still+1 if d<0.05 else 0
        if still==12: stills.append((i-12)/fps)
    prev=g
    if i in want: got[want[i]]=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)
    i+=1
means=np.array(means); print("read",i,"frames =",round(i/fps,3),"s"); dark=np.where(means<4)[0]; 
runs=[]; 
for d in dark:
    if runs and d==runs[-1][1]+1: runs[-1][1]=d
    else: runs.append([d,d])
print("black from-to s:",[(round(a/fps,2),round(b/fps,2)) for a,b in runs]); print("no movement for half a second at:",[round(x,2) for x in stills])
ids=[s["id"] for s in e["shots"]]; cols=8; rows=-(-len(ids)//cols); sh=np.zeros((rows*(H+16),cols*W,3),np.uint8)
for k,x in enumerate(ids):
    r,q=divmod(k,cols); y=r*(H+16)
    if x in got: sh[y:y+H,q*W:q*W+W]=got[x]
    cv2.putText(sh,x[3:],(q*W+4,y+H+12),cv2.FONT_HERSHEY_SIMPLEX,.4,(200,200,200),1)
half=rows//2+rows%2
cv2.imwrite(out.replace(".jpg","_1.jpg"),sh[:half*(H+16)]); cv2.imwrite(out.replace(".jpg","_2.jpg"),sh[half*(H+16):]); print("shots found",len(got),"of",len(ids))
