import subprocess, numpy as np, cv2, sys
S=sys.argv[1]; O=f'{S}/foothold_master/Foothold_Knock_Twice_master.mov'; N='/dev/shm/grip/Foothold_Knock_Twice_master.mov'
def frames(path,start,n):
    cmd=['ffmpeg','-v','error','-i',path,'-vf',f'select=between(n\\,{start}\\,{start+n-1})','-vsync','0','-f','rawvideo','-pix_fmt','rgb24','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.uint8).reshape(-1,1080,1920,3).astype(np.int16)
o=frames(O,416,56); n=frames(N,416,56)   # 416..471
def psnr(a,b):
    m=((a-b)**2).mean(); return 99 if m==0 else 10*np.log10(255**2/m)
for i in range(416,472):
    a,b=o[i-416],n[i-416]
    tag=''
    if i==452: tag=f'  new452 vs old451 PSNR {psnr(n[452-416],o[451-416]):.1f}  new452 vs new451 {psnr(n[452-416],n[451-416]):.1f}'
    print(i, f'new vs old PSNR {psnr(a,b):.1f} dB  max {np.abs(a-b).max()}', tag)
# enlarged sheet of the new file, frames 448..457, grip crop at full size
y0,y1,x0,x1=480,1080,880,1560
def lab(img,t):
    img=np.ascontiguousarray(img); cv2.putText(img,t,(10,40),cv2.FONT_HERSHEY_SIMPLEX,1.2,(0,255,255),3); return img
tiles=[lab(n[i-416][y0:y1,x0:x1,::-1].astype(np.uint8).copy(),f'NEW {i}') for i in range(448,457)]
rows=[np.hstack(tiles[r*3:(r+1)*3]) for r in range(3)]
cv2.imwrite(f'{S}/grip/new_448_456.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88])
