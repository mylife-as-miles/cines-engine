import sys, json, numpy as np
from PIL import Image
D="/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/map_table/"
def L(n): return np.asarray(Image.open(D+n).convert("RGB")).astype(float)
def lum(a): return a@[0.2126,0.7152,0.0722]
c=L("final_string_low_cold_graded.png"); cr=L("final_string_low_cold.png")
print("cold graded: top30% mean %.1f, top 15%% %.1f"%(lum(c[:216]).mean(), lum(c[:108]).mean()))
for nm,(y0,y1,x0,x1) in {"fg left":(600,720,0,400),"fg mid":(600,720,400,800),"fg right":(600,720,880,1280),"utah area":(500,600,850,1050),"wood band":(230,300,0,1280),"mid paper":(380,480,300,700)}.items():
    print("  %-10s graded %.1f raw %.1f"%(nm,lum(c[y0:y1,x0:x1]).mean(),lum(cr[y0:y1,x0:x1]).mean()))
# Oregon disc: bright blob near (336,269)
reg=lum(c[200:340,250:430]); bg=np.median(reg); m=reg>bg+25
ys,xs=np.nonzero(m)
if len(xs): print("  oregon blob: x %d..%d (w %d) y %d..%d (h %d) peak %.0f bg %.0f"%(xs.min()+250,xs.max()+250,xs.max()-xs.min(),ys.min()+200,ys.max()+200,ys.max()-ys.min(),reg.max(),bg))
reg=lum(c[400:500,900:1000]); print("  utah head peak %.0f"%reg.max())
a=L("final_string_low_amber_graded.png"); mt=L("final_string_low_amber_matte.png")
mm=mt.max(axis=2); print("amber matte peak", mt.reshape(-1,3)[mm.argmax()], "pixels>40:", int((mm>40).sum()))
d=np.abs(a-c).sum(axis=2); ys,xs=np.nonzero(d>30); print("amber vs cold changed px:", len(xs))
# core colour along span: pixels where matte >200
sel=mm>200
if sel.any():
    px=a[sel]; print("  amber graded at matte>200: mean", px.mean(0).round(), "max sat", ((px.max(1)-px.min(1))/np.maximum(px.max(1),1)).mean().round(2))
# column profile at x=550 & 800
for x in (550,700,850):
    col=mm[:,x]; idx=np.argsort(col)[-12:]
    print("  matte col x=%d: top rows"%x, sorted([(int(i),int(col[i])) for i in idx]))
s=L("final_sheet_graded.png"); sr=L("final_sheet.png")
print("sheet: NE raw %.0f SW raw %.0f; graded NE %.0f SW %.0f; wood E %.0f"%(lum(sr[100:200,950:1050]).mean(),lum(sr[530:620,180:300]).mean(),lum(s[100:200,950:1050]).mean(),lum(s[530:620,180:300]).mean(),lum(s[200:500,1120:1270]).mean()))
