"""Which shots can be filmed. <gfx python> tools/build/ready.py [todo]  ->  a table, or only the ids still to film, comma separated"""
import os
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import sys,json,re
sys.path.insert(0,"tools"); av,sys.argv=sys.argv,["x"]; import assemble as A
e=json.load(open("design/edit/EDL_v2.json")); warn={}
for w in e["warnings"]: warn.setdefault(w.split(":")[0],[]).append(w.split(": ",1)[1])
FLAT={"v2-01-08","v2-01-09","v2-02-06","v2-02-12","v2-04-01","v2-04-03","v2-04-04","v2-05-03","v2-06-09"}      # these keep a plain slow push (light changes, a car's shake, thin blinds)
FLAT|={k for k,v in json.load(open("design/edit/moves.json")).items() if v is False}                         # put on a plain slow push on purpose (moves.json: false)
rows=[]
for s in e["shots"]:
    r=s["source"]; img=r.get("image") or r.get("clip") or ""; why=[]
    if s["id"] in warn: why+=[w for w in warn[s["id"]] if not (s["id"] in FLAT and w.startswith("no depth"))]
    if r["kind"] in("plate","screen","page") and "/color_" not in img and "/call_room/line/over_" not in img: why.append("old picture "+img.split("stages/")[-1])
    if r["kind"]=="plate" and "/color_" in img and "cam" not in r and s["id"] not in FLAT: why.append("no camera move")
    rows.append((s["id"],s["frames"],A.is_current(s),why,r["kind"],img))
if av[1:]==["todo"]: print(",".join(i for i,n,c,w,k,g in rows if not w and not c)); sys.exit()
ok=[r for r in rows if not r[3]]; print(len(rows),"shots,",len(ok),"ready,",sum(r[2] for r in ok),"of those rendered")
for i,n,c,w,k,g in rows: print(i,n,"RENDERED" if c and not w else "ready" if not w else "-", "; ".join(x[:90] for x in w)[:200])
