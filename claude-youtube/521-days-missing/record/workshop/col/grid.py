import sys,glob,os,numpy as np,cv2
sys.path.insert(0,"tools"); import dolly
from pathlib import Path
S="$WORK/col/"
cells=[]
for a in sys.argv[1:]:
    st,c=a.split("/"); d=f"out/stages/{st}/"
    g=lambda n:[q for q in sorted(glob.glob(d+f"c[0-9]_{n}_graded.png"),reverse=True)]
    p=([q for q in [d+f"color_{c}_graded.png"] if os.path.exists(q)]+g(c)+g(c.replace("_night","").replace("_dawn","")))[0]
    i=cv2.resize(cv2.imread(p),(800,450),interpolation=cv2.INTER_AREA)
    try: z,m=dolly.load(Path(d),c)
    except Exception as e: z=None; print(c,"no depth")
    for k in range(1,10): cv2.line(i,(k*80,0),(k*80,6 if k%5 else 14),(255,255,255),1); cv2.line(i,(0,k*45),(6 if k%5 else 14,k*45),(255,255,255),1)
    if z is not None:
        f=z[(z>0)&(z<9e5)]; print(a,os.path.basename(p),"lens",m["lens_mm"],"focus",m.get("focus_m"),"f/",m.get("fstop"),[round(float(np.percentile(f,q)),2) for q in (.1,1,5,25,50,75,95,99)])
        for y in (.3,.5,.7,.9):
            for x in (.1,.3,.5,.7,.9):
                v=z[int(y*(z.shape[0]-1)),int(x*(z.shape[1]-1))]; t=f"{v:.1f}" if 0<v<1000 else "~"; cv2.putText(i,t,(int(x*800)-14,int(y*450)),0,.38,(0,0,0),3); cv2.putText(i,t,(int(x*800)-14,int(y*450)),0,.38,(80,255,255),1)
    cells.append(i)
while len(cells)%3: cells.append(np.zeros_like(cells[0]))
cv2.imwrite(S+"grid.jpg",np.vstack([np.hstack(cells[i:i+3]) for i in range(0,len(cells),3)]),[1,90])
