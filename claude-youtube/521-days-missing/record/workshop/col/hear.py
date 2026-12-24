"""What does the listening model hear? python hear.py FILE [start len] ...  each: file:start:len"""
import sys, subprocess, os, json, tempfile
os.environ.setdefault("EARSHOT_THREADS","2")
from earshot import api
for a in sys.argv[2:]:
    f,s,l=(a.split(":")+["0","0"])[:3]; t=tempfile.mktemp(suffix=".wav",dir=sys.argv[1])
    subprocess.run(["ffmpeg","-v","error","-y","-ss",s,*(["-t",l] if float(l) else []),"-i",f,"-af","apad=pad_dur=0.6",t],check=True)
    d=api.describe(t); print(os.path.basename(a), json.dumps(d,default=str)[:700],flush=True); os.remove(t)
