import json, sys, os     # settouch.py KEY 'JSON list' [KEY 'JSON' ...]  (null takes a key out); one line for each picture, as the table is kept
p = "design/edit/touch.json"; d = json.load(open(p))
for k, v in zip(sys.argv[1::2], sys.argv[2::2]):
    v = json.loads(v)
    if v is None: d.pop(k, None)
    else: d[k] = v
s = "{\n" + ",\n".join(f" {json.dumps(k)}: {json.dumps(v)}" for k, v in d.items()) + "\n}\n"; json.loads(s)
open(p + ".new", "w").write(s); os.replace(p + ".new", p); print(len(d), "pictures in the table")
