import subprocess, numpy as np, sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/gfx")
from doc_composite import grade_filter
P=[(200,100,50),(100,62,40),(30,30,30),(235,235,235),(255,0,0),(0,255,0),(0,0,255)]
W,H=640,360
img=np.full((H,W,3),128,np.uint8)
pos=[(64+(i%4)*128, 64+(i//4)*128) for i in range(7)]
for (x,y),c in zip(pos,P): img[y:y+64,x:x+64]=c
G=grade_filter()
head,sep,tail=G.rpartition(",noise=")
GY=f"{head},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p{sep}{tail}"
N=24
def run(cmd, inp=None): return subprocess.run(cmd,input=inp,capture_output=True,check=True).stdout
def frames(f, vf=None):
    d=run(["ffmpeg","-v","error","-i",f]+(["-vf",vf] if vf else [])+["-f","rawvideo","-pix_fmt","rgb24","-"])
    return np.frombuffer(d,np.uint8).reshape(-1,H,W,3).astype(np.float64)
def means(a): return [a[:,y+16:y+48,x+16:x+48].reshape(-1,3).mean(0) for x,y in pos]
inp=img.tobytes()*N
ref=np.frombuffer(run(["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-vf",G,"-f","rawvideo","-pix_fmt","rgb24","-"],inp),np.uint8).reshape(-1,H,W,3).astype(np.float64)
G0=G.rpartition(",noise=")[0]
ref0=np.frombuffer(run(["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-vf",G0,"-f","rawvideo","-pix_fmt","rgb24","-"],inp),np.uint8).reshape(-1,H,W,3).astype(np.float64)
T=["-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709"]
for name,vf,tags in [("current",G,T),("fixed",GY,T)]:
    run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-vf",vf,"-c:v","libx264","-crf","16","-pix_fmt","yuv420p",*tags,"g.mp4"],inp)
    for dn,dvf in [("default",None),("accurate","scale=in_color_matrix=bt709:in_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=rgb24")]:
        m=means(frames("g.mp4",dvf))
        for rn,r in [("ref grain rgb",ref),("ref no grain",ref0)]:
            e=[np.abs(a-b).max() for a,b in zip(m,means(r))]
            print(f"{name:8s} dec {dn:8s} vs {rn:13s} max {max(e):.2f}  per patch "+" ".join(f"{x:.1f}" for x in e))
print("ref grain rgb means", [tuple(round(v) for v in x) for x in means(ref)])
