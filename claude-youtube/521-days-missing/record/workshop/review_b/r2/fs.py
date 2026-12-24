"""fs.py id:f,f,f ... : writes full-size frames (finishing curve on) to r2/full/<id>_<frame>.jpg; seeks, one ffmpeg at a time"""
import sys, os, subprocess, time
R="/home/user/cines-engine/claude-youtube/521-days-missing"; sys.path.insert(0,R+"/tools"); import finish_lut
O="$WORK/review_b/r2/full/"
t0=time.time()
for a in sys.argv[1:]:
    i,_,fr=a.partition(":"); f=f"{R}/out/film/shots/v2-{i}.mp4"
    for k in [int(x) for x in fr.split(",")]:
        o=f"{O}{i}_{k:03d}.jpg"
        if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f): continue
        subprocess.run(["ffmpeg","-v","error","-y","-threads","1","-ss",f"{max(0,(k-.25)/24):.4f}","-i",f,"-frames:v","1","-vf",finish_lut.FILTER+",format=yuvj420p","-q:v","2",o],cwd=R)
    print(i,round(time.time()-t0,1),flush=True)
