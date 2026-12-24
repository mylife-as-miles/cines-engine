"""contact sheet of a video: sheet.py VIDEO OUT.jpg START END STEP COLS WIDTH"""
import subprocess,sys,numpy as np,cv2
v,out,a,b,st,cols,w=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7]); h=int(round(w*428/854/2)*2)
p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",v,"-an","-vf",f"fps=1/{st}:round=down:start_time=0,scale={w}:{h}:flags=area","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE); F=[]
while True:
    d=p.stdout.read(w*h*3)
    if len(d)<w*h*3: break
    f=np.frombuffer(d,np.uint8).reshape(h,w,3).copy(); t=a+len(F)*st; s=f"{int(t//60)}:{t%60:04.1f}" if st<1 else f"{int(t//60)}:{int(t%60):02d}"
    cv2.putText(f,s,(4,h-6),0,w/700,(0,0,0),3,cv2.LINE_AA); cv2.putText(f,s,(4,h-6),0,w/700,(255,255,255),1,cv2.LINE_AA); F.append(f)
while len(F)%cols: F.append(np.zeros((h,w,3),np.uint8))
cv2.imwrite(out,np.vstack([np.hstack(F[i:i+cols]) for i in range(0,len(F),cols)]),[1,84]); print(len(F))
