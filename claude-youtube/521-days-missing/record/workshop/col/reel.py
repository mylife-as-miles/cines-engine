"""A preview of finished graphics with the narration, the music running straight through and their small sounds: reel.py OUT.mp4 shot[:voice_until] ..."""
import json,os,subprocess,sys
from pathlib import Path
out,items=sys.argv[1],[a.split(":") for a in sys.argv[2:]]
E={s["id"]:s for s in json.load(open("design/edit/EDL_v2.json"))["shots"]}
cmd,fc,t,vid,mix=["ffmpeg","-y","-hide_banner","-loglevel","error"],[],0.0,[],[]
n=0
def add(*a):
    global n
    cmd.extend(a); n+=1; return n-1
for it in items:
    s=E[it[0]]; d=s["frames"]/24; i=add("-i",f"out/gfx3/{it[0]}.mp4"); fc.append(f"[{i}:v]setpts=PTS-STARTPTS,fps=24,format=yuv420p[v{i}]"); vid.append(f"[v{i}]")
    u=float(it[1]) if len(it)>1 else d; j=add("-ss",f"{s['start']:.4f}","-t",f"{u:.4f}","-i","out/audio/mix_v2_gfx_narration.flac"); ms=int(round(t*1000))
    fc.append(f"[{j}:a]aformat=channel_layouts=stereo:sample_rates=48000,afade=t=out:st={u-.03:.3f}:d=0.03,adelay={ms}:all=1[a{j}]"); mix.append(f"[a{j}]")
    f=Path(f"audio/sfx/gfx/{it[0]}.flac")
    if f.exists(): k=add("-i",str(f)); fc.append(f"[{k}:a]aformat=channel_layouts=stereo:sample_rates=48000,adelay={ms}:all=1[a{k}]"); mix.append(f"[a{k}]")
    t+=d
m=add("-t",f"{t:.3f}","-i","audio/score/v2_one.flac")
q=subprocess.run(["ffmpeg","-hide_banner","-t",f"{t:.3f}","-i","audio/score/v2_one.flac","-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr
I=float([l for l in q.splitlines() if l.strip().startswith("I:")][-1].split()[1]); g=-25.0-I; print("music",I,"LUFS, gain",round(g,1))
fc.append(f"[{m}:a]aformat=channel_layouts=stereo:sample_rates=48000,volume={g:.2f}dB,afade=t=in:d=1.2,afade=t=out:st={t-1.2:.3f}:d=1.2[mu]"); mix.append("[mu]")
fc.append("".join(vid)+f"concat=n={len(vid)}:v=1:a=0[v]"); fc.append("".join(mix)+f"amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=0:{t:.3f},alimiter=limit=0.84:level=false[a]")
cmd+=["-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","20","-maxrate","14M","-bufsize","20M","-profile:v","high","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-ar","48000","-movflags","+faststart","-t",f"{t:.3f}",out]
subprocess.run(cmd,check=True); print(out,round(t,2),"s",os.path.getsize(out)//1000,"kB")
