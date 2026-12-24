"""New score against the approved one, bar by bar (K-weighted loudness), holes and steps. python compare.py one|two"""
import sys, os, json, numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing"; S=os.environ["S"]
sys.path.insert(0,R+"/audio/tools"); sys.path.insert(0,S+"/agents/music")
import score_v2 as sc
from levels import rd, lufs_blocks, db
w=sys.argv[1]; new=R+f"/audio/score/v2_{w}.flac"; old=S+f"/agents/music/old/v2_{w}_old.flac"
h=.05; A=lufs_blocks(rd(new,2)); B=lufs_blocks(rd(old,2))
L=lambda P,a,b: float(db(P[int(a/h):max(int(a/h)+1,int(b/h))].mean()))
if w=="one":
    F=sc.Form(sc.clock(sc.EDL)); O=sc.Form(sc.clock(S+"/col/edl_before_voices.json")); m={round(F.new(i)):i for i in range(79)}; n,bar,obar=F.bars,F.bar,O.bar
else:
    ck=sc.clock(sc.EDL); e=ck["09.04"][1]-(ck["08.04"][0]-.04); q=sc.piece_two(e); n=len(q[2]); bar=e/n; obar=45.602/12
    new_i=[b for b in range(n) if b not in q[3]]; m={b:i for i,b in enumerate(new_i)}
row=[]
for b in range(n):
    a=L(A,b*bar,(b+1)*bar); o=L(B,m[b]*obar,(m[b]+1)*obar) if b in m else None; row.append((b,a,o))
off = 2.34 if w=="one" else 4.34      # the old files were raised to a peak of -3 dBFS
row=[(b,a,None if o is None else o-off) for b,a,o in row]
d=[a-o for b,a,o in row if o is not None]
print(w,"bars",n,"difference to the approved version, bars that were there before: mean %.2f dB, range %.2f to %.2f"%(np.mean(d),min(d),max(d)))
for i in range(0,n,8): print("  "+"  ".join(f"{b:2d}{'*' if o is None else ' '}{a:6.1f}{'' if o is None else f'({a-o:+.1f})'}" for b,a,o in row[i:i+8]))
k=np.convolve(A,np.ones(20)/20,"valid"); kd=db(k)      # 1 s windows
end=int((n*bar)/h)
s=np.abs(kd[20:end]-kd[:end-20]); j=int(s.argmax()); kb=db(np.convolve(B,np.ones(20)/20,"valid")); eb=int((267.29 if w=="one" else 45.6)/h); sb=np.abs(kb[20:eb]-kb[:eb-20])
print("  quietest second %.1f LUFS at %.1f s; loudest %.1f at %.1f s"%(kd[20:end].min(),kd[20:end].argmin()*h+1,kd[:end].max(),kd[:end].argmax()*h))
print("  largest change from one second to the next %.1f dB at %.1f s (approved version %.1f dB)"%(s[j],j*h+1,sb.max()))
print("  loudness by 5 s:"," ".join("%.0f"%L(A,t,t+5) for t in np.arange(0,n*bar,5)))
import subprocess
