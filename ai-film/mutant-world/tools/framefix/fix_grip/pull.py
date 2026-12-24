import subprocess, numpy as np, cv2, sys
S=sys.argv[1]; M=f'{S}/foothold_master/Foothold_Knock_Twice_master.mov'
A='/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/05154c77-412578.mp4'
def frames(path,start,n,w,h):
    cmd=['ffmpeg','-v','error','-i',path,'-vf',f'select=between(n\\,{start}\\,{start+n-1})','-vsync','0','-f','rawvideo','-pix_fmt','bgr24','-']
    raw=subprocess.run(cmd,capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,h,w,3)
m=frames(M,444,18,1920,1080)   # 444..461
a=frames(A,444,20,1280,720)    # take A 444..463
y0,y1,x0,x1=300,1080,640,1620
def lab(img,t):
    img=img.copy(); cv2.putText(img,t,(10,40),cv2.FONT_HERSHEY_SIMPLEX,1.2,(0,255,255),3); return img
# master sheet: frames 446..457 (12) in 4x3, half scale
tiles=[lab(cv2.resize(m[i-444][y0:y1,x0:x1],None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA),f'M{i}') for i in range(446,458)]
rows=[np.hstack(tiles[r*4:(r+1)*4]) for r in range(3)]
cv2.imwrite(f'{S}/grip/sheet_master.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85])
ta=[]
for j in range(445,461,1):
    f=cv2.resize(a[j-444],(1920,1080),interpolation=cv2.INTER_LANCZOS4)[y0:y1,x0:x1]
    ta.append(lab(cv2.resize(f,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA),f'A{j}'))
rows=[np.hstack(ta[r*4:(r+1)*4]) for r in range(4)]
cv2.imwrite(f'{S}/grip/sheet_takeA.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85])
# match each master frame to the best take A frame on the whole picture at 640x360
small=lambda f: cv2.resize(f,(640,360),interpolation=cv2.INTER_AREA).astype(np.float32)
for i in range(444,462):
    d=[np.abs(small(m[i-444])-small(a[j])).mean() for j in range(len(a))]
    k=int(np.argmin(d)); print(i,'-> A',444+k,round(d[k],2), 'second',sorted(d)[1].__round__(2))
