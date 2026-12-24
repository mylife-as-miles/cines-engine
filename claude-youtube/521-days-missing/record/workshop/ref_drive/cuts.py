"""cuts, brightness and colour of the reference, from small pictures at 12.5 frames a second"""
import subprocess,sys,numpy as np,cv2,json
a,b,out=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]; w,h=96,48
p=subprocess.Popen(["ffmpeg","-v","error","-threads","1","-ss",str(a),"-t",str(b-a),"-i","ref.mp4","-an","-vf",f"fps=12.5,scale={w}:{h}:flags=area","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE); last=None; R=[]; H0=None
while True:
    d=p.stdout.read(w*h*3)
    if len(d)<w*h*3: break
    f=np.frombuffer(d,np.uint8).reshape(h,w,3); g=f.astype(np.float32); l=g@np.array([.0722,.7152,.2126]); hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); H=cv2.calcHist([hsv],[0,1,2],None,[12,4,4],[0,180,0,256,0,256]); H/=H.sum()
    diff=0 if last is None else float(np.abs(g-last).mean()); hd=0 if H0 is None else float(np.abs(H-H0).sum())
    R.append([round(a+len(R)/12.5,2),round(diff,1),round(hd,2),round(float(l.mean()),1),round(float(np.percentile(l,90)),1),round(float(np.percentile(l,99)),1),round(float((hsv[...,1]/255*(l/255>.08)).mean()),3)]); last=g; H0=H
json.dump(R,open(out,"w")); print(out,len(R))
