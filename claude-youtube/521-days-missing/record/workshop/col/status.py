"""status.py: what every shot of the cut shows right now (color picture, older picture, finished clip, old page, nothing)."""
import json, os, sys, collections
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; c=json.load(open(R+"design/edit/cut_v2.json"))["shots"]; n=collections.Counter(); out=collections.defaultdict(list)
for s in c:
    if s.get("clip"): k="clip ok" if os.path.exists(R+s["clip"]) else "clip MISSING"; w=s["clip"].split("/")[-1]
    elif s.get("plate"):
        st,cam=s["plate"].split("/"); p=f"{R}out/stages/{st}/color_{cam}_graded.png"; k="color picture" if os.path.exists(p) else "older or none"; w=s["plate"]
        r=s.get("reveal")
        if r and not os.path.exists(R+r["file"]): w+=" (+word/light missing)"
    elif s.get("gfx"): k="old page"; w=f"{s['gfx']}"
    else: k="other"; w=s.get("kind")
    n[k]+=1; out[k].append(f"{s['id'][3:]} {w}")
print(dict(n))
for k,v in out.items(): print(f"\n{k}: "+"; ".join(v))
