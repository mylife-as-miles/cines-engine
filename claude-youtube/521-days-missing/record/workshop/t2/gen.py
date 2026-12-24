exec(open('plan.py').read().split('if __name__')[0])
import collections
def mm(t): return f"{int(t//60)}:{int(t%60):02d}"
by = collections.OrderedDict()
for a in allshots: by.setdefault(a[0], []).append(a)
win = {i:(s,e) for i,s,e in windows}
HARD = {"03.03","08.03","01.04"}
out = {}
for c in [f"{n:02d}" for n in range(1,13)]:
    rows = ["| Line | Film time | Sec | Shots |", "| --- | --- | --- | --- |"]
    for i,(s,e) in win.items():
        if not (i.startswith(c+".")): continue
        if i == "01.T": label = "title (no voice)"
        elif i == "12.E": label = "end (no voice)"
        else: label = i + (" **HARD**" if i in ("03.03","08.03") else "")
        cells = []
        for k,a in enumerate(by[i],1):
            _, t, d, kind, src, see, move, words = a
            w = f" Words: {words}." if words else ""
            cells.append(f"**{k}.** `{kind}` {src.replace('EST ','**EST** ')} ({d:.1f} s): {see}. *{move}*.{w}")
        rows.append(f"| {label} | {mm(s)} | {e-s:.1f} | " + "<br>".join(cells).replace("|","/") + " |")
    out[c] = "\n".join(rows)
    first = [i for i in win if i.startswith(c+".")][0]
    last = [i for i in win if i.startswith(c+".")][-1]
    n = sum(len(by[i]) for i in win if i.startswith(c+"."))
    out[c+"_meta"] = f"{mm(win[first][0])}–{mm(win[last][1])}, {n} shots"
import json; json.dump(out, open('tables.json','w'))
durs=[a[2] for a in allshots]
print(len(allshots), sum(durs)/len(durs), windows[-1][2])
for c in sorted(k for k in out if k.endswith('_meta')): print(c, out[c])
