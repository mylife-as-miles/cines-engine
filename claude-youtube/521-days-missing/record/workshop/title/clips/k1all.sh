S=$WORK; cd /home/user/cines-engine/claude-youtube/521-days-missing
$S/gfxenv/bin/python - out/footage/v2-05-08k.mp4 $S/title/clips/k1all.jpg <<'E'
import subprocess,sys,numpy as np,cv2
raw=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-vf","scale=1920:1080:in_color_matrix=bt709,format=bgr24","-f","rawvideo","-"],capture_output=True).stdout
v=np.frombuffer(raw,np.uint8).reshape(-1,1080,1920,3); print(len(v))
ims=[cv2.putText(cv2.resize(v[k][400:1060,380:1180],None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA),str(k),(5,18),0,.5,(0,255,255),1) for k in range(0,80,4)]
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(ims[i:i+5]) for i in range(0,20,5)]))
E
