import sys, subprocess, numpy as np
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/tools")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/gfx")
import check_colour as C, doc_composite as D
SB = sys.argv[1]
img = C.plate_image(); bx = C.boxes()
def grade_ref(vf, n=12):
    p = subprocess.run(["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","24","-i","-","-vf",vf,"-f","rawvideo","-pix_fmt","rgb24","-"], input=img.tobytes()*n, capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8).reshape(n,1080,1920,3)
    ms=[C.box_means(f,bx) for f in a]; return {k: np.mean([m[k] for m in ms],0) for k in ms[0]}
g = D.grade_filter(); g0 = g.rpartition(",noise=")[0]
ref_rgbgrain = grade_ref(g); ref0 = grade_ref(g0)
# the grain's mean, -0.5 a plane, as RGB when it lands on BT.709 4:2:0 planes
dy, dc = -0.5/219, -0.5/224
sh = np.array([dy+1.5748*dc, dy-0.1873*dc-0.4681*dc, dy+1.8556*dc])*255
print("yuv grain shift (RGB levels)", sh.round(2), " rgb grain shift", (np.mean([ref_rgbgrain[k]-ref0[k] for k in ref0],0)).round(2))
for f in ["doc_plate.mp4","montage.mp4","split.mp4","plate_type.mp4","out/film/shots/cc-plate.mp4","out/film/shots/cc-type.mp4"]:
    for exact in (False, True):
        acc={}
        for k,fr in enumerate(C.frames(f"{SB}/{f}", exact)):
            if f=="montage.mp4" and k>=6: break
            if f=="split.mp4": pass
            m=C.box_means(fr,bx)
            for kk,v in m.items(): acc.setdefault(kk,[]).append(v)
        rows=[0] if f in ("plate_type.mp4","out/film/shots/cc-type.mp4") else [0,1,2]
        keys=[k for k in acc if k[0] in rows and (f!="split.mp4" or k[1]<7)]
        e1=max(np.abs(np.mean(acc[k],0)-ref_rgbgrain[k]).max() for k in keys)
        e2=max(np.abs(np.mean(acc[k],0)-ref0[k]).max() for k in keys)
        e3=max(np.abs(np.mean(acc[k],0)-(ref0[k]+sh)).max() for k in keys)
        e4=max(np.abs(np.mean(acc[k],0)-(ref0[k]-0.5)).max() for k in keys)
        print(f"{f:32s} {'exact ' if exact else 'ffmpeg'}  vs RGB-grain ref {e1:.2f}  vs no-grain {e2:.2f}  vs no-grain+YUV-grain-mean {e3:.2f}  vs no-grain+RGB-grain-mean {e4:.2f}")
