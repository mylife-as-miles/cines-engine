"""All finished parts in the order of the film, with its voice, music and sounds at the film's own levels.
parts_film.py OUT.mp4 [--audio]    one decoder at a time, so it needs little memory"""
import json,os,subprocess,sys,time
import numpy as np
sys.path.insert(0,"audio/tools"); import mix as M
SR=48000; out=sys.argv[1]; W,H=1280,720
E={s["id"]:s for s in json.load(open("design/edit/EDL_v2.json"))["shots"]}; ids=list(E)
G=set("01-01 03-03 03-04 04-01 04-03 04-04 04-08 04-09 05-03 05-04 05-05 05-08 05-13 07-02 07-11 08-05 09-01".split())     # finished moving graphics, read from their own files
# first shot, last shot, the voice that is heard: (from, to in the film's time, start inside the part or None = where it stands in the film)
R=[("01-01","01-01",[(0,5.2,None)]),("01-03","01-06",[(8.60,19.1,None)]),("02-03","02-03",[(37.62,42.0,None)]),("02-06","02-08",[(53.4,59.45,None)]),("02-13","02-13",[]),
("03-03","03-05",[(82.98,91.95,None)]),("03-10","04-01",[(108.5,115.4,None)]),("04-03","04-04",[(120.06,127.1,None)]),("04-06","04-06",[(130.2,132.95,None)]),("04-08","04-09",[(135.95,145.0,None)]),
("05-03","05-06",[(150.08,162.3,None)]),("05-08","05-08",[(162.45,166.42,.1)]),("05-13","06-01",[(179.55,189.2,None)]),("06-04","06-04",[(194.3,197.5,None)]),("06-07","06-07",[(207.05,209.35,None)]),
("06-10","06-10",[(213.36,216.04,None)]),("07-01","07-06",[(218.95,236.1,None)]),("07-09","07-11",[(241.95,255.0,None)]),("08-05","08-05",[(266.12,270.5,None)]),("09-01","09-01",[(290.7,295.9,None)])]
two="08-05"                                                                                                     # from here the second piece of music
words=json.load(open("$WORK/v2plan/words.json")); say=[]
seen=set()
for v in json.load(open("design/edit/EDL_v2.json"))["voice"]:
    k=v["id"].rstrip("abcdefghijklmnopqrstuvwxyz")
    if k not in seen: seen.add(k); say+=[(v["start"]+a,v["start"]+b) for _,a,b in words[k]["words"]]
parts=[]; t=0
for a,b,vo in R:
    run=ids[ids.index("v2-"+a):ids.index("v2-"+b)+1]; f=sum(E[i]["frames"] for i in run); parts.append((run,t,E[run[0]]["start"],f,vo)); t+=f
total=t; N=int(round(total/24*SR)); print(len(sum((p[0] for p in parts),[])),"shots",total,"frames",round(total/24,2),"s")
nar=M.ff_read("out/audio/mix_v2_now_narration.flac",ch=1); bed=M.ff_read("out/audio/parts_bed_without_narration.flac",ch=2)
voice=np.zeros(N,np.float32); rest=np.zeros((N,2),np.float32); spk=np.zeros(N,bool); x=int(.12*SR)
for run,f0,s0,f,vo in parts:
    p=int(round(f0/24*SR)); n=int(round(f/24*SR)); q=int(round(s0*SR))
    b=bed[max(0,q-x):q+n+x].copy()
    if len(b)<n+2*x: b=np.concatenate([np.zeros((n+2*x-len(b),2),np.float32),b]) if q<x else np.concatenate([b,np.zeros((n+2*x-len(b),2),np.float32)])
    r=np.sin(np.linspace(0,np.pi/2,2*x,dtype=np.float32))[:,None]; b[:2*x]*=r; b[-2*x:]*=r[::-1]                # the places melt into each other over a quarter of a second
    lo=max(0,p-x); hi=min(N,p+n+x); rest[lo:hi]+=b[lo-(p-x):hi-(p-x)]
    for a,z,at in vo:
        A,Z=int(a*SR),int(z*SR); c=M.edges(nar[A:Z].copy(),.012); d=p+(A-q if at is None else int(at*SR)); 
        if d<0: c=c[-d:]; d=0
        c=c[:N-d]; voice[d:d+len(c)]+=c
        for u,w in say:
            if u<z and w>a: k=d+int((u-a)*SR); spk[max(0,k):min(N,k+int((w-u)*SR))]=True
MX=json.load(open("audio/cues_v2.json"))["mix"]; score=np.zeros((N,2),np.float32)
def piece(path,t0,t1,fi,fo,db):
    y=M.ff_read(path,ch=2); l,_,_=M.measure(y); a,z=int(t0*SR),int(t1*SR); y=y[:z-a].copy()*M.db2(-28.5-l+db); n=len(y)
    if fi: k=int(fi*SR); y[:k]*=(np.linspace(0,1,k,dtype=np.float32)**2)[:,None]
    k=int(fo*SR); y[-k:]*=(np.linspace(1,0,k,dtype=np.float32)**1.5)[:,None]; score[a:a+n]+=y
T2=next(p[1] for p in parts if p[0][0]=="v2-"+two)/24
at=lambda k: next(p[1] for p in parts if "v2-"+k in p[0])/24                                                      # the film's own level curve, at the same places
curve=[(0,6),(at("02-03"),3),(at("03-03"),0),(at("04-01"),1),(at("05-03"),2),(at("06-01"),0),(at("07-01"),-1),(T2,-1)]
piece("audio/score/v2_one.flac",0,T2+1.2,1.2,1.5,0.0); piece("audio/score/v2_two.flac",T2,total/24,0,1.2,0.0)
tt=np.arange(N)/SR; g=np.interp(tt,[a for a,_ in curve],[b for _,b in curve]); g[tt>=T2]=0; score*=M.db2(g.astype(np.float32))[:,None]
score*=M.db2(json.load(open("out/audio/mix_v2_now.json"))["gain_db"])                                          # the two stems already carry the film's last gain
score*=M.db2(MX["score_gain_db"]); score*=M.duck_env(spk,N,MX["duck_down_s"],MX["duck_up_s"],MX["duck_db"],MX["lookahead_s"],MX["merge_gap_s"])[:,None]
film=M.ff_read("out/audio/mix_v2_now_without_narration.flac",ch=2); k=min(len(film),len(bed)); film=film[:k]-bed[:k]                      # the film's music alone
e=lambda y:10*np.log10((y.astype(np.float64)**2).mean()+1e-12); X=[]; Y=[]
for run,f0,s0,fr,vo in parts[1:]:
    c,d=int(f0/24*SR),int((f0+fr)/24*SR); X.append((c+d)/2/SR); Y.append(float(np.clip(e(film[int(s0*SR):int((s0+fr/24)*SR)])-e(score[c:d]),-7,10)))
score*=M.db2(np.interp(tt,X,Y).astype(np.float32))[:,None]                                                    # as loud in every part as the film's music is there; the piece itself plays straight through
mix=score+rest+voice[:,None]; I,_,_=M.measure(mix); gain=-14.2-I
def rms(y): h=int(.4*SR); k=len(y)//h; return 10*np.log10((y[:k*h].reshape(k,h,-1).astype(np.float64)**2).mean((1,2))+1e-12)
on=spk[:len(rms(voice))*int(.4*SR)].reshape(-1,int(.4*SR)).mean(1)>.6; print("before mastering",round(I,1),"LUFS; music under the voice",round(float(np.median(rms(voice)[on]-rms(score)[on])),1),"dB")
wav=out[:-4]+".wav"; mix.astype(np.float32).tofile(wav+".f32")
for _ in range(4):
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i",wav+".f32","-af",f"volume={gain:.2f}dB,alimiter=limit=0.79:attack=3:release=60:level=false:asc=true,aresample=192000,alimiter=limit=0.79:attack=1:release=30:level=false,aresample={SR}","-c:a","pcm_s16le",wav],check=True)
    i,l,p=M.measure_file(wav)
    if abs(i+14.2)<.25: break
    gain+=-14.2-i
os.remove(wav+".f32"); print("sound",i,"LUFS, peak",p,"dB, gain",round(gain,2))
if "--audio" in sys.argv:
    for run,f0,s0,fr,vo in parts:
        a,b=int(s0*SR),int((s0+fr/24)*SR); c,d=int(f0/24*SR),int((f0+fr)/24*SR); e=lambda y:10*np.log10((y.astype(np.float64)**2).mean()+1e-12)
        print("  music",run[0][3:],"film",round(e(film[a:b]),1),"here",round(e(score[c:d]),1))
    sys.exit()
enc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","yuv420p","-s",f"{W}x{H}","-r","24","-i","-","-i",wav,"-map","0:v","-map","1:a","-c:v","libx264","-preset","fast","-crf","22","-maxrate","3800k","-bufsize","7600k","-g","48","-profile:v","high","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv","-c:a","aac","-b:a","192k","-ar",str(SR),"-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
t0=time.time(); size=W*H*3//2
for run,*_ in parts:
    for i in run:
        f=f"out/gfx3/{i}.mp4" if i[3:] in G else f"out/film/shots/{i}.mp4"
        p=subprocess.Popen(["ffmpeg","-v","error","-i",f,"-an","-vf",f"scale={W}:{H}:flags=bicubic,format=yuv420p","-f","rawvideo","-"],stdout=subprocess.PIPE,bufsize=size*4); n=0; last=b""
        while True:
            b=p.stdout.read(size)
            if len(b)<size: break
            if n<E[i]["frames"]: enc.stdin.write(b); last=b
            n+=1
        p.wait()
        if n!=E[i]["frames"]: print("  frames",i,n,"instead of",E[i]["frames"])
        for _ in range(E[i]["frames"]-n): enc.stdin.write(last)
enc.stdin.close(); enc.wait(); os.remove(wav); print(out,os.path.getsize(out)//1000,"kB",round(time.time()-t0),"s")
