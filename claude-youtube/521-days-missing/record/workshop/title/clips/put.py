import json, sys
from pathlib import Path
# put.py ID '{"json": ...}' : sets one NEW shot entry in design/edit/footage.json, leaves all others byte for byte as they are
p=Path("/home/user/cines-engine/claude-youtube/521-days-missing/design/edit/footage.json"); old=Path(__file__).with_name("footage_before.json").read_text()
MINE={"v2-05-08k","v2-06-10h","v2-06-10m","v2-06-08f","v2-08-09d","v2-01-02c","v2-09-03b","v2-08-04m","v2-06-07c_hold","v2-07-03a"}
i=sys.argv[1]; assert i in MINE, i
d=json.loads(p.read_text()); d["shots"][i]=json.loads(sys.argv[2]); p.write_text(json.dumps(d,indent=1,ensure_ascii=False))
a,b=json.loads(old),json.loads(p.read_text())
assert all(b["shots"][k]==v for k,v in a["shots"].items()) and all(b["sources"][k]==v for k,v in a["sources"].items()) and all(a[k]==b[k] for k in ("grades","about")), "an old entry changed"
print(i,"set;",len(b["shots"]),"shots")
