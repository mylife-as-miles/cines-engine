"""dry_river.py IN.mp4 OUT.mp4|OUT.jpg: the hills of the river clip turned from lush green to dry olive and ochre; water, sky and light stay"""
import sys, subprocess, numpy as np, cv2
cv2.setNumThreads(2)
src,out=sys.argv[1:3]
c=cv2.VideoCapture(src); n=int(c.get(7))
def dry(f):
    h=cv2.cvtColor(f.astype(np.float32)/255,cv2.COLOR_BGR2HSV); H,S,V=h[...,0],h[...,1],h[...,2]
    w=np.clip((H-42)/14,0,1)*np.clip((168-H)/26,0,1)          # yellow-green to green
    w=cv2.GaussianBlur(w,(0,0),1.2)
    h[...,0]=H*(1-w)+w*(40+(H-60)*.16)
    h[...,1]=S*(1-w*.38)
    h[...,2]=V*(1+w*.06)
    return (np.clip(cv2.cvtColor(h,cv2.COLOR_HSV2BGR),0,1)*255+.5).astype(np.uint8)
if out.endswith(".jpg"):
    r=[]
    for i in (0,68):
        c.set(1,i); ok,f=c.read(); r.append(np.vstack([cv2.resize(f,(960,540)),cv2.resize(dry(f),(960,540))]))
    cv2.imwrite(out,np.hstack(r),[1,90]); sys.exit()
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1920x1080","-r","24","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","10","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv",out],stdin=subprocess.PIPE)
for i in range(n):
    ok,f=c.read()
    if not ok: break
    p.stdin.write(dry(f).tobytes())
p.stdin.close(); p.wait(); print(i+1,"frames")
