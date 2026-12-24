"""Final against its preview: python pair.py STAGE CAM [PREVIEW PREFIX c1]  -> numbers and col/full.jpg"""
import sys,os,cv2,numpy as np
S="$WORK/col/"; st,cam=sys.argv[1:3]; pre=sys.argv[3] if len(sys.argv)>3 else "c1"; d=f"/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/{st}/"
def m(x):
    l=x[...,::-1]@np.array([.2126,.7152,.0722]); return [round(float(v),1) for v in (l.mean(),*np.percentile(l,(50,90,99)))]
b=cv2.imread(d+f"color_{cam}_graded.png"); p=d+f"{pre}_{cam}_graded.png"; print(st,cam,b.shape,"final",m(b),"preview",m(cv2.imread(p)) if os.path.exists(p) else None); cv2.imwrite(S+"full.jpg",b,[1,94])
