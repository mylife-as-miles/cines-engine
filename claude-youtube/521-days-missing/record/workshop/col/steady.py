import sys,json,subprocess,numpy as np,cv2
sys.path.insert(0,"tools"); import tone
T=json.load(open("design/edit/tones.json"))["v2-01-01"]; n=126; w,h=480,270
raw=subprocess.run(["ffmpeg","-v","error","-i","out/gfx3/v2-01-01.mp4","-frames:v",str(n),"-vf",f"scale={w}:{h}:flags=area:in_color_matrix=bt709,format=rgb24","-f","rawvideo","-"],capture_output=True).stdout
fr=[raw[k*w*h*3:(k+1)*w*h*3] for k in range(n)]
Y=lambda b:(np.frombuffer(b,np.uint8).reshape(h,w,3)@np.float32([.2126,.7152,.0722]))
out={}
for name,tn in (("toned, not steadied",{k:v for k,v in T.items() if k!="steady"}),("steadied",T)):
    g=list(tone.frames(tn,n,fr,w,h,24,"out/gfx3/v2-01-01.mp4",0)); out[name]=g
    m=np.array([Y(b).mean() for b in g]); L=np.array([((Y(b)/255)**2.2) for b in g])
    d=np.abs(np.diff(L.mean((1,2)))); print(name,"mean",m.round().astype(int)[:60:4].tolist(),"largest step",d.max().round(4)," share of the picture that changes by a tenth within 3 frames, most:",max(((np.abs(L[i+3]-L[i])>.1).mean() for i in range(n-3))).round(3))
m=np.array([Y(b).mean() for b in fr]); L=np.array([((Y(b)/255)**2.2) for b in fr]); print("as it was",m.round().astype(int)[:60:4].tolist(),"largest step",np.abs(np.diff(L.mean((1,2)))).max().round(4),"share",max(((np.abs(L[i+3]-L[i])>.1).mean() for i in range(n-3))).round(3))
ix=[4,12,20,28,36,44,52,60,75,90,105,120]
cv2.imwrite(sys.argv[1],cv2.cvtColor(np.vstack([np.hstack([np.frombuffer(out["steadied"][i],np.uint8).reshape(h,w,3) for i in ix[r:r+4]]) for r in (0,4,8)]),cv2.COLOR_RGB2BGR),[1,90])
