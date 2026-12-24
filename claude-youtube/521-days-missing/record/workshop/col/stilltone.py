"""stilltone.py OUT.jpg COLS WIDTH shot:picture …   finished-look stills of a graphic with the shot's tone on them"""
import sys,json,numpy as np,cv2
sys.path.insert(0,"tools"); import tone
T=json.load(open("design/edit/tones.json")); out,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); k=[]
for a in sys.argv[4:]:
    s,_,p=a.partition(":"); im=cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB); r=tone.apply(im,T.get(s,{}),u=.5,t=99.) if s in T else im
    r=r.astype(np.float32); y=r@np.float32([.2126,.7152,.0722]); print(s,p.split("_")[-1],f"{y.mean():.0f}/{np.percentile(y,90):.0f}/{np.percentile(y,99):.0f}"); k.append(cv2.resize(np.clip(r,0,255).astype(np.uint8),(w,w*9//16),interpolation=cv2.INTER_AREA))
while len(k)%c: k.append(k[0]*0)
cv2.imwrite(out,cv2.cvtColor(np.vstack([np.hstack(k[i:i+c]) for i in range(0,len(k),c)]),cv2.COLOR_RGB2BGR),[1,90])
