import subprocess, numpy as np, cv2, sys
S=sys.argv[1]; M=f'{S}/foothold_master/Foothold_Knock_Twice_master.mov'
A='/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/05154c77-412578.mp4'
def frames(path,start,n,w,h):
    cmd=['ffmpeg','-v','error','-i',path,'-vf',f'select=between(n\\,{start}\\,{start+n-1})','-vsync','0','-f','rawvideo','-pix_fmt','bgr24','-']
    raw=subprocess.run(cmd,capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,h,w,3)
m=frames(M,450,7,1920,1080)
a=frames(A,451,5,1280,720)
y0,y1,x0,x1=480,1080,880,1560
def lab(img,t):
    img=np.ascontiguousarray(img.copy()); cv2.putText(img,t,(10,40),cv2.FONT_HERSHEY_SIMPLEX,1.2,(0,255,255),3); return img
up=lambda f: cv2.resize(f,(1920,1080),interpolation=cv2.INTER_LANCZOS4)
row1=np.hstack([lab(m[i][y0:y1,x0:x1],f'M{450+i}') for i in (1,2,3)])
row2=np.hstack([lab(up(a[k])[y0:y1,x0:x1],f'A{451+k}') for k in (0,2,4)])
cv2.imwrite(f'{S}/grip/full_451_453.jpg',np.vstack([row1,row2]),[cv2.IMWRITE_JPEG_QUALITY,88])
row3=np.hstack([lab(m[i][y0:y1,x0:x1],f'M{450+i}') for i in (0,4,6)])
cv2.imwrite(f'{S}/grip/full_450_454_456.jpg',row3,[cv2.IMWRITE_JPEG_QUALITY,88])
# where does M452 differ from A453 (overlay) vs line pass
d=np.abs(m[2].astype(np.int16)-up(a[2]).astype(np.int16)).max(2)
for t in (40,60,80): print(t,(d>t).sum())
ys,xs=np.where(d>60); print('bbox >60',xs.min(),xs.max(),ys.min(),ys.max())
