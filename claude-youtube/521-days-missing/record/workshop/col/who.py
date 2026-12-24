"""who.py SECONDS: processor time used per program over a short window, with its weight"""
import os, time, sys
S="$WORK"; R="/home/user/cines-engine/claude-youtube/521-days-missing"
def snap():
    d={}
    for p in os.listdir("/proc"):
        if p.isdigit():
            try:
                f=open(f"/proc/{p}/stat").read(); r=f[f.rindex(")")+2:].split(); d[p]=(int(r[11])+int(r[12]), r[3])
            except Exception: pass
    return d
a=snap(); time.sleep(float(sys.argv[1])); b=snap(); T=float(sys.argv[1])*os.sysconf("SC_CLK_TCK"); G={}
for p,(c,s) in b.items():
    u=(c-a.get(p,(0,0))[0]) if p in a else c
    if u<=0: continue
    try: ag=open(f"/proc/{p}/autogroup").read().split(); k=ag[0]; n=ag[2]
    except Exception: k,n="?","?"
    try: cmd=open(f"/proc/{p}/cmdline").read().replace("\0"," ").replace(S,"S").replace(R,"R")[:130]
    except Exception: cmd=""
    g=G.setdefault(k,[0,n,0,""]); g[0]+=u
    if u>g[2]: g[2]=u; g[3]=cmd
for k,(u,n,_,c) in sorted(G.items(),key=lambda x:-x[1][0])[:16]: print(f"{100*u/T:6.0f}%  w{n:>4}  {c}")
