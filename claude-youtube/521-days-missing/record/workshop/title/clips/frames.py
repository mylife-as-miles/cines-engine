import subprocess, sys, numpy as np, cv2
# frames.py CLIP W H "k,k,k" OUT COLS SCALE [x0,y0,x1,y1] : named source frames, optional crop, side by side (private look)
clip,W,H,ks,out,C,sc=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),[int(x) for x in sys.argv[4].split(",")],sys.argv[5],int(sys.argv[6]),float(sys.argv[7])
box=[int(v) for v in sys.argv[8].split(",")] if len(sys.argv)>8 else [0,0,W,H]
fps=30000/1001 if not clip.endswith("b.mp4") else 30.0
ims=[]
for k in ks:
    raw=subprocess.run(["ffmpeg","-v","error","-ss",f"{max(0,(k-.4)/fps):.6f}","-i",clip,"-frames:v","1","-an","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(H,W,3)[box[1]:box[3],box[0]:box[2]]
    a=cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC).copy()
    cv2.putText(a,f"#{k} {k/fps:.2f}",(8,20),0,.6,(0,255,255),1,cv2.LINE_AA); ims.append(a)
while len(ims)%C: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+C]) for i in range(0,len(ims),C)]),[1,88]); print(out)
