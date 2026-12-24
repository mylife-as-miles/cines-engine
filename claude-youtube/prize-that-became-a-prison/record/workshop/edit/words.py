import re
src=open("/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/design/script/SCRIPT_V2.md").read()
chs=re.split(r"\n## (\d\d) · ",src)
tot=0
for i in range(1,len(chs),2):
    n=chs[i]; body=chs[i+1]
    v=body.split("**VOICE")[1].split("**DIRECTION**")[0]
    v=v.split("\n",1)[1]
    paras=[p.strip().replace("\n"," ") for p in v.split("\n\n") if p.strip()]
    wc=0
    for p in paras:
        if p.startswith("*("): print("   ",p); continue
        p2=re.sub(r"\*\(.*?\)\*","",p)
        w=len(p2.split()); wc+=w
        print(f"  {w:3d} {p2[:90]}")
    tot+=wc
    print(n, wc)
print("total",tot)
