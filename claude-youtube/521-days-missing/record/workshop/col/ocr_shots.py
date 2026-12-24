"""ocr_shots.py N id id …: the text reader of ocr_film.py on N frames of each finished shot; says only where a private word stands"""
import sys, re, io, contextlib, runpy, os, subprocess, cv2
from concurrent.futures import ThreadPoolExecutor
S="$WORK"; R="/home/user/cines-engine/claude-youtube/521-days-missing/out/film/shots/"
N,ids=int(sys.argv[1]),sys.argv[2:]; sys.argv=[S+"/agents/facts/private_words.py"]
with contextlib.redirect_stdout(io.StringIO()): kinds=runpy.run_path(S+"/agents/facts/private_words.py")["kinds"]
words={k:re.sub(r"[^a-z]","",w.lower()) for k,w in kinds.items()}
def near(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,y in enumerate(b,1): q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
        p=q
    return p[-1]
def job(a):
    i,k,im=a; g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); g=cv2.createCLAHE(3,(8,8)).apply(g); g=cv2.resize(g,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC); out=[]
    for pic in (g,255-g):
        r=subprocess.run(["tesseract","-","-","--psm","11","-l","eng"],input=cv2.imencode(".png",pic)[1].tobytes(),capture_output=True,env=dict(os.environ,OMP_THREAD_LIMIT="1")).stdout.decode("utf8","ignore"); out+=re.findall(r"[A-Za-z']{3,}",r)
    bad=[]
    for w in out:
        v=re.sub(r"[^a-z]","",w.lower())
        for n,p in words.items():
            if (v==p) if len(p)<4 else (p in v or (abs(len(v)-len(p))<=1 and near(v,p)<=(1 if len(p)>5 else 0))): bad.append((n,"exact" if v==p else "like"))
    return i,k,len([w for w in out if len(w)>3]),bad
J=[]
for i in ids:
    c=cv2.VideoCapture(R+i+".mp4"); n=int(c.get(7)); W={int((j+.5)*n/N) for j in range(N)}; k=0
    while c.grab():
        if k in W: J.append((i,k,c.retrieve()[1]))
        k+=1
with ThreadPoolExecutor(3) as p: res=list(p.map(job,J))
for i in ids: print(i,"words read:",[r[2] for r in res if r[0]==i],"PRIVATE:",[(r[1],b) for r in res if r[0]==i for b in r[3]])
