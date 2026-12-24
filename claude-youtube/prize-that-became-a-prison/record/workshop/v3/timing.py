import re, sys, importlib.util
spec = importlib.util.spec_from_file_location("rows", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def words(s):
    s = re.sub(r"[—]", " ", s)
    toks = re.findall(r"[A-Za-z0-9']+(?:[-'][A-Za-z0-9]+)*", s)
    n = 0
    for t in toks:
        n += 2 if re.fullmatch(r"(19|20)\d\d", t) else 1   # a year is spoken as two words
    return n

def dur(r):
    if r["kind"] == "hold": return r["secs"]
    w = words(r["text"])
    if r["kind"] == "vo":
        rate = r.get("rate") or m.VO_RATE[r["ch"]]
    else:
        rate = r.get("rate") or (m.TIM24 if r["year"] == 2024 else m.TIM26)
    return w / rate * 60

t = 0.0; T = {}; chap = {}
for i, r in enumerate(m.R):
    r["start"] = t; T[r["id"]] = t
    d = dur(r); r["dur"] = d
    t += d + (r["gap"] if r["kind"] != "hold" else 0)
    r["end"] = t
    c = chap.setdefault(r["ch"], dict(start=r["start"], vo_w=0, vo_s=0, tim_w=0, tim_s=0, hold_s=0))
    c["end"] = t
    if r["kind"] == "vo": c["vo_w"] += words(r["text"]); c["vo_s"] += d
    elif r["kind"] == "tim": c["tim_w"] += words(r["text"]); c["tim_s"] += d
    else: c["hold_s"] += d

def fmt(s): return f"{int(s//60)}:{s%60:04.1f}"
if __name__ == "__main__":
    tot_vo = sum(c["vo_w"] for c in chap.values()); tot_tim = sum(c["tim_s"] for c in chap.values())
    for k, c in chap.items():
        print(k, fmt(c["start"]), fmt(c["end"]), f"{c['end']-c['start']:.1f}s", "vo", c["vo_w"], f"{c['vo_s']:.1f}s", "tim", c["tim_w"], f"{c['tim_s']:.1f}s", "hold", f"{c['hold_s']:.1f}")
    print("total", fmt(t), "vo words", tot_vo, "tim s", f"{tot_tim:.1f}")
    if len(sys.argv) > 2:
        for r in m.R: print(r["id"], fmt(r["start"]), f"{r['dur']:.1f}")
