import subprocess,sys,numpy as np,cv2
clip,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fps=30000/1001
raw=subprocess.run(["ffmpeg","-v","error","-ss",f"{(a-.5)/fps:.6f}","-i",clip,"-frames:v",str(b-a+1),"-an","-fps_mode","passthrough","-vf","format=gray,scale=640:360","-f","rawvideo","-"],capture_output=True).stdout
v=np.frombuffer(raw,np.uint8).reshape(-1,360,640); r=[]
for i in range(1,len(v)):
    p=cv2.goodFeaturesToTrack(v[i-1],400,.01,7); q,ok,_=cv2.calcOpticalFlowPyrLK(v[i-1],v[i],p,None,winSize=(41,41),maxLevel=5)
    d=(q-p)[ok.ravel()==1].reshape(-1,2); r.append(np.median(d,0)*3)
r=np.array(r); print("x",np.round(r[:,0]).astype(int).tolist()); print("y",np.round(r[:,1]).astype(int).tolist())
