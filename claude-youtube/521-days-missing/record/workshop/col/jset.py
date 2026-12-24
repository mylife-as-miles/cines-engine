#!/usr/bin/env python3
"""jset.py FILE KEY JSON|null : set one top-level key of a JSON table under a lock (null removes it); the rest stays."""
import fcntl, json, sys, os
f, k, v = sys.argv[1:4]
with open("/tmp/cines_json.lock", "w") as L:
    fcntl.flock(L, fcntl.LOCK_EX)
    d = json.load(open(f)); old = d.get(k)
    if v == "null": d.pop(k, None)
    else: d[k] = json.loads(v)
    t = f + ".new"
    json.dump(d, open(t, "w"), indent=1, ensure_ascii=False); open(t, "a").write("\n"); os.replace(t, f)
print("was", json.dumps(old)); print("now", v)
