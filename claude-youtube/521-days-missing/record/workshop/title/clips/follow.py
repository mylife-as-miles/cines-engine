import subprocess,sys,json,numpy as np,cv2
# follow.py CLIP A B REF OUT.jpg name:x0,y0,x1,y1 ... : where a small label stands on every source frame (template match, from REF outwards)
clip,a,b,ref,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; fps=30000/1001; beg=.036
raw=subprocess.run(["ffmpeg","-v","error","-ss",f"{(a-.5)/fps+beg:.6f}","-i",clip,"-frames:v",str(b-a+1),"-an","-fps_mode","passthrough","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
v=np.frombuffer(raw,np.uint8).reshape(-1,720,1280,3); g=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in v]; res={}
def edge(x):
    x=x.astype(np.float32); return x-cv2.GaussianBlur(x,(0,0),6)
for arg in sys.argv[6:]:
    n,r=arg.split(":"); x0,y0,x1,y1=[int(t) for t in r.split(",")]
    t=edge(g[ref-a])[y0:y1,x0:x1]; w,h=x1-x0,y1-y0; p={ref:(x0,y0,1.0)}
    for way in (1,-1):
        i=ref
        while a<=i+way<=b:
            q=p[i]; prev=p.get(i-way,q); gx,gy=2*q[0]-prev[0],2*q[1]-prev[1]; m=26
            X0,Y0=max(0,int(gx)-m),max(0,int(gy)-m); X1,Y1=min(1280,int(gx)+w+m),min(720,int(gy)+h+m)
            c=cv2.matchTemplate(edge(g[i+way-a])[Y0:Y1,X0:X1],t,cv2.TM_CCOEFF_NORMED); _,s,_,l=cv2.minMaxLoc(c)
            p[i+way]=(X0+l[0],Y0+l[1],s); i+=way
    res[n]=[[i,p[i][0]+w/2,p[i][1]+h/2] for i in sorted(p)]
    print(n,[(i,int(p[i][0]+w/2),int(p[i][1]+h/2),round(p[i][2],2)) for i in sorted(p)][::4])
json.dump(res,open(out.replace(".jpg",".json"),"w"))
ims=[]
for i in range(a,b+1,7):
    x=v[i-a].copy()
    for n in res:
        c=[q for q in res[n] if q[0]==i][0]; cv2.circle(x,(int(c[1]),int(c[2])),4,(0,0,255),-1)
    ims.append(cv2.resize(x[300:720,300:1000],None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA))
while len(ims)%5: ims.append(ims[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(ims[k:k+5]) for k in range(0,len(ims),5)]))
