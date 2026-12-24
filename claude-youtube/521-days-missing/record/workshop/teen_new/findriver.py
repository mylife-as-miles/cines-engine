import cv2, sys, numpy as np
ref=cv2.VideoCapture(sys.argv[1]); ok,a=ref.read(); n=int(ref.get(7))
g=lambda f: cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(96,54),interpolation=cv2.INTER_AREA).astype(np.float32)
a=g(a); best=[]
for src in sys.argv[2:]:
    c=cv2.VideoCapture(src); fps=c.get(5); i=0
    while True:
        ok,f=c.read()
        if not ok: break
        best.append((float(np.abs(g(f)-a).mean()),i/fps,src)); i+=1
best.sort()
print("ref frames",n,"| best:",[(round(d,2),round(t,3),s.rsplit('/',1)[-1]) for d,t,s in best[:3]])
