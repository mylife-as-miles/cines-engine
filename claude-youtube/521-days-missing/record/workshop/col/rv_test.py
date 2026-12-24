import sys, types, numpy as np, cv2
sys.path.insert(0,"/home/user/cines-engine/claude-youtube/521-days-missing/tools"); sys.argv=["assemble.py"]
import importlib.util
sp=importlib.util.spec_from_file_location("asm","/home/user/cines-engine/claude-youtube/521-days-missing/tools/assemble.py"); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
D="$WORK/col/"
a=np.full((1080,1920,3),(40,30,20),np.uint8); b=a.copy(); cv2.putText(b,"GOODNIGHT",(200,500),0,6,(230,240,250),24); cv2.putText(b,"MAY 29, 2025",(210,700),0,2.4,(200,220,250),9); cv2.putText(b,"UTAH",(1300,700),0,2.4,(200,220,250),9)
cv2.imwrite(D+"rva.png",a); cv2.imwrite(D+"rvb.png",b); import os
m.ROOT=type(m.ROOT)("/")
rv={"image":D[1:]+"rvb.png","parts":[{"box":[0,0,1,.52],"t0":.2,"dur":.7,"wipe":True},{"box":[0,.52,.6,1],"t0":.6,"dur":.5,"wipe":True},{"box":[.6,.52,1,1],"t0":1.2,"dur":.4,"wipe":True}]}
src={"kind":"plate","image":D[1:]+"rva.png","move":{"push":0},**m.plan_move({"push":0},48,(1920,1080),[.5,.5],1.0),"reveal":rv}
F=[np.frombuffer(f,np.uint8).reshape(1080,1920,3) for f in m.plate_frames(src,48)]
print(len(F), "first = plain:", float(np.abs(F[0].astype(int)-cv2.cvtColor(a,4)).mean())<.6, "| last = words:", float(np.abs(F[-1].astype(int)-cv2.cvtColor(b,4)).mean())<.6)
I=[cv2.resize(F[i],(480,270),interpolation=cv2.INTER_AREA)[...,::-1] for i in (3,7,10,14,18,22,26,30,34)]
cv2.imwrite(D+"rv.jpg",np.vstack([np.hstack(I[i:i+3]) for i in (0,3,6)]))
print("zoom", src.get("zoom"), src.get("focus") or src.get("c"))
w=cv2.warpAffine(cv2.cvtColor(b,4), m.move_affine(src,47,48),(1920,1080),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
print("last frame against the word picture under the same move:", float(np.abs(F[-1].astype(int)-w).mean()), int(np.abs(F[-1].astype(int)-w).max()))
