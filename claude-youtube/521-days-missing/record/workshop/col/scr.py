"""scr.py STAGE CAM blank.png tex.mp4 gain [n] : a screen shot's first, middle and last frame through the edit's own compositor and camera"""
import sys,json,tempfile,cv2,numpy as np,subprocess
sys.path.insert(0,"tools"); import assemble as A
S="$WORK/col/"
st,cam,blank,tex,gain=sys.argv[1:6]; n=int(sys.argv[6]) if len(sys.argv)>6 else 3
mv=json.load(open("design/edit/moves.json")).get(f"{st}/{cam}")
src=dict(kind="screen",image=blank,pins=f"out/stages/{st}/color_{cam}.corners.json",tex=dict(image=tex),tex_gain=float(gain),cam=mv,depth=f"out/stages/{st}/{cam}.depth.json")
for i,b in enumerate(A.composite_frames(src,n,tempfile.mkdtemp())):
    cv2.imwrite(S+f"scr_{i}.png",cv2.cvtColor(np.frombuffer(b,np.uint8).reshape(1080,1920,3),cv2.COLOR_RGB2BGR))
print("ok")
