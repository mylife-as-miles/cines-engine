import subprocess, sys, numpy as np, cv2
# eyes.py CLIP A B STEP x0,y0,x1,y1 OUT COLS SCALE : one small region over many source frames (private look)
clip,a,b,st=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); x0,y0,x1,y1=[int(v) for v in sys.argv[5].split(",")]
fps=30.0 if clip.endswith("b.mp4") else 30000/1001
raw=subprocess.run(["ffmpeg","-v","error","-ss",f"{(a-.5)/fps:.6f}","-i",clip,"-frames:v",str(b-a+1),"-an","-fps_mode","passthrough","-vf",f"crop={x1-x0}:{y1-y0}:{x0}:{y0}","-pix_fmt","bgr24","-f","rawvideo","-"],capture_output=True).stdout
v=np.frombuffer(raw,np.uint8).reshape(-1,y1-y0,x1-x0,3); C=int(sys.argv[7]); sc=float(sys.argv[8]); ims=[]
for i in range(0,len(v),st):
    q=cv2.resize(v[i],None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA).copy(); cv2.putText(q,str(a+i),(4,14),0,.45,(0,255,255),1,cv2.LINE_AA); ims.append(q)
while len(ims)%C: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(sys.argv[6],np.vstack([np.hstack(ims[i:i+C]) for i in range(0,len(ims),C)]),[1,88])
