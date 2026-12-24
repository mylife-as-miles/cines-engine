"""pull.py id[:f1,f2,...] ... : full-size frames (1920x1080, finishing curve on) of film shots, one decode per shot, into r1/f/<id>_<frame>.jpg"""
import sys, subprocess, os
R="/home/user/cines-engine/claude-youtube/521-days-missing"; D="$WORK/review_b/r1/f/"
import json
os.chdir(R)
FL="accurate_rnd+full_chroma_int+full_chroma_inp"
F=f"scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=bicubic+{FL},format=gbrp16le,lut3d=file=design/edit/finish.cube:interp=tetrahedral"
E={s["id"]:s["frames"] for s in json.load(open("design/edit/EDL_v2.json"))["shots"]}
for a in sys.argv[1:]:
    i,_,fr=a.partition(":"); n=E[i]
    k=sorted({int(x) for x in fr.split(",")}) if fr else sorted({0,n//4,n//2,3*n//4,n-1})
    k=[min(x,n-1) for x in k]
    if all(os.path.exists(f"{D}{i}_{x:03d}.jpg") for x in k): continue
    sel="+".join(f"eq(n\\,{x})" for x in k)
    tmp=f"{D}tmp_{i}_%02d.jpg"
    subprocess.run(["ffmpeg","-v","error","-y","-threads","1","-i",f"out/film/shots/{i}.mp4","-vf",f"select='{sel}',"+F+",format=yuvj444p","-fps_mode","passthrough","-frames:v",str(len(k)),"-q:v","2","-threads","1",tmp])
    for j,x in enumerate(k,1):
        p=tmp%j
        if os.path.exists(p): os.replace(p,f"{D}{i}_{x:03d}.jpg")
    print(i,k,flush=True)
