import sys,json,cv2,numpy as np,subprocess
sys.path.insert(0,"tools"); sys.argv=["x"]; import assemble as A
S="$WORK/"
o=json.load(open("design/edit/overrides_v2.json"))["v2-02-11"]["flyer"]
if not (A.ROOT/o["on"]).exists(): o={**o,"on":"../../../../../"+S+"lt2/q5.png","off":"../../../../../"+S+"lt2/q6.png"}
import os; o={**o,"on":os.path.relpath(o["on"]) if not o["on"].startswith("/") else o["on"]}
o["on"],o["off"]=S+"lt2/q5.png",S+"lt2/q6.png"
n=125; town=cv2.cvtColor(cv2.resize(cv2.imread("out/stages/lake_town/c2_drone.png"),(1920,1080),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB)
town=cv2.GaussianBlur(town,(0,0),4)
src={"flyer":o}
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","24","-i","-","-vf","scale=960:540","-crf","20","-pix_fmt","yuv420p",S+"col/fly.mp4"],stdin=subprocess.PIPE)
keep={}
for i,f in enumerate(A.flyer_frames(src,n,(town.tobytes() for _ in range(n)))):
    ff.stdin.write(f)
    if i in (0,12,13,14,15,30,62,95,124): keep[i]=cv2.cvtColor(np.frombuffer(f,np.uint8).reshape(1080,1920,3),cv2.COLOR_RGB2BGR)
ff.stdin.close(); ff.wait()
I=[cv2.resize(k,(853,480),interpolation=cv2.INTER_AREA) for k in keep.values()]
cv2.imwrite(S+"col/fly.jpg",np.vstack([np.hstack(I[i:i+3]) for i in range(0,9,3)]),[1,90]); print(list(keep))
