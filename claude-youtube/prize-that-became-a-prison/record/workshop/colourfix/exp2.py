import subprocess, numpy as np
P=[(200,100,50),(100,62,40),(30,30,30),(235,235,235),(255,0,0),(0,255,0),(0,0,255)]
W,H=64*len(P),64
img=np.zeros((H,W,3),np.uint8)
for i,c in enumerate(P): img[:,i*64:(i+1)*64]=c
def enc(vf, out, extra=()):
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-i","-"]+(["-vf",vf] if vf else [])+["-c:v","libx264","-crf","14","-pix_fmt","yuv420p",*extra,out]
    subprocess.run(cmd,input=img.tobytes(),check=True)
def dec(f, flags=None, vf=None):
    cmd=["ffmpeg","-v","error"]+(["-sws_flags",flags] if flags else [])+["-i",f,"-frames:v","1"]+(["-vf",vf] if vf else [])+["-f","rawvideo","-pix_fmt","rgb24","-"]
    return np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,np.uint8).reshape(H,W,3)
def decf(f, m):
    d=subprocess.run(["ffmpeg","-v","error","-i",f,"-frames:v","1","-f","rawvideo","-pix_fmt","yuv444p","-sws_flags","neighbor","-"],capture_output=True,check=True).stdout
    a=np.frombuffer(d,np.uint8).reshape(3,H,W).astype(np.float64)
    y=(a[0]-16)/219; cb=(a[1]-128)/224; cr=(a[2]-128)/224
    kr,kb={"709":(0.2126,0.0722),"601":(0.299,0.114)}[m]; kg=1-kr-kb
    r=y+2*(1-kr)*cr; b=y+2*(1-kb)*cb; g=(y-kr*r-kb*b)/kg
    return np.clip(np.stack([r,g,b],-1)*255,0,255)
def means(rgb): return [rgb[16:48,i*64+16:i*64+48].reshape(-1,3).mean(0) for i in range(len(P))]
def report(name, rgb):
    m=means(rgb); e=[np.abs(np.array(x)-np.array(c)).max() for x,c in zip(m,P)]
    print(f"{name:40s} max {max(e):5.2f} | "+" ".join(f"({x[0]:.0f},{x[1]:.0f},{x[2]:.0f})" for x in m))
T=["-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709"]
enc(None,"cur.mp4",T); enc("scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","fix.mp4",T)
enc("scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd,format=yuv420p","fixa.mp4",T)
enc(None,"canvas.mp4")
for f,m in [("cur.mp4","709"),("fix.mp4","709"),("fixa.mp4","709"),("canvas.mp4","601")]:
    report(f+" swscale default", dec(f))
    report(f+" swscale accurate_rnd+full_chroma_int", dec(f,"bicubic+accurate_rnd+full_chroma_int"))
    report(f+" float by tag", decf(f,m))
    zm={"709":"709","601":"470bg"}[m]
    report(f+" zscale", dec(f, vf=f"zscale=matrixin={zm}:rangein=limited:transferin=709:primariesin=709:transfer=709:primaries=709:matrix=709:range=full,format=rgb24"))
