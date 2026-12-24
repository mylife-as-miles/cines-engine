import json, os
p="out/preview/cut_now.json"; c=json.load(open(p)); m=json.load(open("design/edit/moves.json")); c["name"]="now"
for s in c["shots"]:
    k=s["id"] if s["id"] in m else s.get("plate")
    if s["id"] in ("v2-08-07","v2-02-04","v2-02-05","v2-08-09"): s["move"]={**s.get("move",{}),"cam":False}
    if s["id"] in ("v2-01-02","v2-01-07","v2-05-11","v2-05-12"):
        q=dict(m[k]); q["arc"]=round(q["arc"]*.35,2); q["dolly"]=6; q.pop("rise",None); s["move"]={**s.get("move",{}),"cam":q}
    if s["id"]=="v2-06-07": s["move"]={**s.get("move",{}),"cam":{**m[k],"arc":-1.0,"dolly":7}}       # no second render behind the head yet
    if s["id"]=="v2-05-12": s["layers"]=[]
    if s["id"]=="v2-08-04" and not os.path.exists("out/stages/house_exterior/c2_door_afternoon_graded.png"): s["c"]=[0.5,0.33]; s["z"]=1.56; s["move"]={"push":4,"cam":False}   # over the grey post of the old preview
    if s["id"]=="v2-02-10": s["c"]=[0.36,0.36]; s["z"]=1.38; s["move"]={"push":4}      # the same preview twice in a row: closer to the car and the house
json.dump(c,open(p,"w"),indent=1,ensure_ascii=False)
