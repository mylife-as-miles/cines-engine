import json
F="/home/user/cines-engine/claude-youtube/521-days-missing"
plan=json.load(open(f"{F}/design/shotplan.json"))
timing=json.load(open(f"{F}/audio/vo/timing_scratch.json"))
EXIST={"house_exterior":"wide approach window door high street","basement_room":"stairs_door room figure phone window",
"call_room":"wide over screen listen standing table","canyon_river":"road rail water water_gone away",
"lake_town":"lake street porch window dawn_lake dawn_porch","gamer_room":"desk screen headset door parent chair",
"game_table":"ring shadow two top chain","search_desk":"wide map calendar folders phone deputy",
"desert_road":"night_away day_response day_side stop stop_bar","girl_room":"wide cable backpack doorway dawn_wide",
"courtroom":"wide bench table"}
EXIST={k:set(v.split()) for k,v in EXIST.items()}
req=set()
for r in plan["stage_requests"]:
    for c in r["cam"].split(","):
        req.add((r["stage"],c.strip()))
errs=[]
ids=[s["id"] for s in plan["shots"]]
assert len(ids)==len(set(ids)), "duplicate ids"
by={}
for s in plan["shots"]:
    by.setdefault(s["line"],[]).append(s)
    assert set(s)=={"id","line","from","to","kind","stage","cam","dial","gfx","over","see","move","words","hero","note"}
    assert s["kind"] in ("3d","gfx","doc","map","photo","type"), s["id"]
    assert s["over"] in ("full","screen","page","frame"), s["id"]
    if s["stage"]:
        ok = s["cam"] in EXIST.get(s["stage"],set()) or (s["stage"],s["cam"]) in req
        if not ok: errs.append(f"{s['id']}: {s['stage']}.{s['cam']} not in stages.json nor requested")
        if (s["stage"],s["cam"]) not in req and s["stage"] not in EXIST: errs.append(f"unknown stage {s['stage']}")
gnames={g["name"] for g in plan["gfx"]}
for s in plan["shots"]:
    if s["gfx"]:
        for g in s["gfx"].split("+"):
            if g not in gnames: errs.append(f"{s['id']}: gfx {g} not specified")
# coverage
for t in timing:
    L=by.get(t["id"])
    if not L: errs.append(f"line {t['id']} has no shots"); continue
    L=sorted(L,key=lambda s:s["from"])
    if L[0]["from"]>1e-9: errs.append(f"{t['id']} starts at {L[0]['from']}")
    if L[-1]["to"]<1-1e-9: errs.append(f"{t['id']} ends at {L[-1]['to']}")
    for a,b in zip(L,L[1:]):
        if abs(a["to"]-b["from"])>1e-9: errs.append(f"{t['id']} gap/overlap {a['id']}->{b['id']}")
    for s in L:
        if s["to"]<=s["from"]: errs.append(f"{s['id']} empty")
lines_in_plan=set(by); lines_t={t["id"] for t in timing}
if lines_in_plan-lines_t: errs.append(f"unknown lines {lines_in_plan-lines_t}")
# film order
order=[(s["line"],s["from"]) for s in plan["shots"]]
lid_index={t["id"]:i for i,t in enumerate(timing)}
keys=[(lid_index[l],f) for l,f in order]
assert keys==sorted(keys), "shots not in film order"
# chapter supers point at real shots
for c in plan["chapters"]:
    assert c["super"]["on_shot"] in ids
for g in plan["gfx"]:
    for u in g["used_by"]: assert u in ids
    if not g["used_by"]: errs.append(f"gfx {g['name']} unused")
print("errors:",errs if errs else "none")
print("shots",len(ids),"lines covered",len(by),"of",len(timing))
