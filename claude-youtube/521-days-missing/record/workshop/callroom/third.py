import subprocess,sys,numpy as np
def L(p):
    a=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(540,960,3)/255.
    return (a**2.2)@[.2126,.7152,.0722]
a,b=L(sys.argv[1]),L(sys.argv[2])
for n,s in (("top",slice(0,180)),("mid",slice(180,360)),("low",slice(360,540))): print(n,"stops %.2f"%np.log2(b[s].mean()/a[s].mean()), "median %.2f"%np.log2(np.median(b[s])/np.median(a[s])))
