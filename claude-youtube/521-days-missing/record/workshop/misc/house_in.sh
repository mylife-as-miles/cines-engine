#!/bin/bash
# waits for the house by day, then puts it into the plan, the edit list and the film
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK
until grep -q "^exit" $S/col/aft_final.log; do sleep 2; done
ls -la --time-style=+%H:%M:%S out/stages/house_exterior/color_approach_afternoon.png || exit 1
python3 - <<'E'
import json
p="design/shotplan_v2.json"; raw=open(p).read(); d=json.loads(raw); n=0
def walk(o):
    global n
    if isinstance(o,dict):
        if o.get("id")=="v2-08-03":
            o.update(kind="3d",stage="house_exterior",cam="approach",dial={"TIME":"afternoon"},see="Our own house in the low sun of the afternoon, dry grass in front, no car and nobody.",note="No crop of KUTV's picture of the real main street (10 Nov 2026) is free of a stranger's home or shop that would be taken for the house, so it is not used."); n+=1
        for v in o.values(): walk(v)
    elif isinstance(o,list): [walk(v) for v in o]
walk(d); assert n==1,n
d["plates"]["v2-08-03"]="house_exterior/final_approach_afternoon"
ind=1 if raw.split("\n",2)[1].startswith(" \"") else 2
open(p,"w").write(json.dumps(d,ensure_ascii=False,indent=ind)+("\n" if raw.endswith("\n") else ""))
E
python3 $S/col/jset.py design/edit/overrides_v2.json v2-08-03 '{"move":{"push":5,"drift":-1.2},"c":[0.5,0.5]}'
python3 $S/col/setmove.py v2-08-03 false
python3 $S/col/jset.py design/edit/tones.json v2-08-03 "${TONE:-{\"ev\":0.0,\"sat\":0.95\}}"
bash $S/col/relist.sh | tail -1
git diff --stat design/shotplan_v2.json
