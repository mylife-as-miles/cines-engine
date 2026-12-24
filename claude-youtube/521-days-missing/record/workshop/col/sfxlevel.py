"""How each graphic sound sits: over the music and room (400 ms before it, dB), and under the voice while it plays."""
import json,subprocess,numpy as np,sys
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; n=sys.argv[1]
rd=lambda f:np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar","48000","-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2).mean(1)
rep=json.load(open(R+f"out/audio/{n}.json")); g=10**(rep["gain_db"]/20)
import glob
v=rd(glob.glob(R+f"out/audio/{n}_narration.flac")[0]); r=rd(glob.glob(R+f"out/audio/{n}_without_narration.flac")[0])
E={s["id"]:s for s in json.load(open(R+"design/edit/EDL_v2.json"))["shots"]}; P=json.load(open(R+"audio/foley_v2.json"))["shots"]
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); K=480
for s,ev in P.items():
    f=rd(R+f"audio/sfx/gfx/{s}.flac")*g; t0=E[s]["start"]; bg=np.zeros_like(r); i=int(t0*48000); j=min(len(r),i+len(f)); bed=r.copy(); bed[i:j]-=f[:j-i]
    for t,k,o in ev:
        a=int(t*48000); L=f[a:a+9600]; w=max(db(L[q:q+K]) for q in range(0,max(1,len(L)-K),240)); b=i+a; pre=db(bed[max(0,b-19200):b+1]); vo=max(db(v[q:q+4800]) for q in range(max(0,b-4800),min(len(v)-4800,b+9600),2400))
        print(f"{s} {t:5.2f} {k:15} sound {w:6.1f}  over music+room {w-pre:+5.1f} dB   under the voice {vo-w:5.1f} dB")
