import json,sys                                     # setmove.py KEY 'JSON' [KEY 'JSON' ...]   ('null' takes a key out)
p="design/edit/moves.json"; d=json.load(open(p))
for k,v in zip(sys.argv[1::2],sys.argv[2::2]):
    v=json.loads(v)
    if v is None: d.pop(k,None)
    else: d[k]=v
pics={k:v for k,v in d.items() if not k.startswith("v2-")}; shots={k:v for k,v in sorted(d.items()) if k.startswith("v2-")}
open(p,"w").write("{\n"+",\n".join(f' {json.dumps(k)}: {json.dumps(v)}' for k,v in {**pics,**shots}.items())+"\n}\n"); json.load(open(p)); print(len(d),"moves")
