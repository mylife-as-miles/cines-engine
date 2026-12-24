"""one middle picture of every shot of the last full film, with its id: filmsheet.py FILM OUT.jpg [first last] [cols width]"""
import json,subprocess,sys,numpy as np,cv2
e=json.load(open("design/edit/EDL_v2.json"))["shots"]; film,out=sys.argv[1:3]; ids=[s["id"] for s in e]; a,b=(sys.argv[3],sys.argv[4]) if len(sys.argv)>4 else (ids[0],ids[-1]); cols,w=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>6 else (10,256); h=w*9//16
t=0;T={}
for s in e: T[s["id"]]=(t,s["frames"]); t+=s["frames"]
pick={T[i][0]+T[i][1]//2:i for i in ids[ids.index(a):ids.index(b)+1]}; F=[]; lo,hi=min(pick),max(pick)
p=subprocess.Popen(["ffmpeg","-v","error","-threads","2","-ss",f"{max(0,lo/24-.02):.3f}","-t",f"{(hi-lo)/24+.3:.3f}","-i",film,"-an","-vf",f"scale={w}:{h}:flags=area","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE); n=lo
while True:
    d=p.stdout.read(w*h*3)
    if len(d)<w*h*3: break
    if n in pick:
        f=np.frombuffer(d,np.uint8).reshape(h,w,3).copy(); s=pick[n][3:]; cv2.putText(f,s,(4,h-5),0,w/640,(0,0,0),3,cv2.LINE_AA); cv2.putText(f,s,(4,h-5),0,w/640,(255,255,255),1,cv2.LINE_AA); F.append(f)
    n+=1
while len(F)%cols: F.append(np.zeros((h,w,3),np.uint8))
cv2.imwrite(out,np.vstack([np.hstack(F[i:i+cols]) for i in range(0,len(F),cols)]),[1,86]); print(len(pick),"shots")
