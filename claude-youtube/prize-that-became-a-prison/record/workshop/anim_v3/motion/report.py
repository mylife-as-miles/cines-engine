import json, statistics as st, collections, sys
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/"
A = "$WORK/analysis/"
mot = json.load(open(A + sys.argv[1]))["shots"]
edl = json.load(open(ROOT + "design/edit/EDL_v3.json"))["shots"]
cut = json.load(open(ROOT + "design/edit/cut_v3.json"))
pace = {s["id"]: s.get("pace", "match") for c in cut["chapters"] for s in c["shots"] if "plate" in s}
assert len(mot) == len(edl)
rows = []
for e, m in zip(edl, mot):
    if e["cat"] != "3d" or m["cam_px_per_quarter_s"] is None:
        continue
    p = m["cam_px_per_quarter_s"] * 4 / 320 * 100
    rows.append((e["id"], e["source"].get("move", "match"), pace.get(e["id"]), e["source"].get("speed"), round(p, 2), round(e["duration"], 2), m["luma"]))
ps = [r[4] for r in rows]
q = st.quantiles(ps, n=4)
print(f"3D shots {len(rows)}: median {st.median(ps):.2f} %/s, p25 {q[0]:.2f}, p75 {q[2]:.2f}; under 1 %/s: {sum(p < 1 for p in ps)}; under 1.2: {sum(p < 1.2 for p in ps)}")
by = collections.defaultdict(list)
for r in rows:
    by[r[2]].append(r[4])
for k, l in by.items():
    qq = st.quantiles(l, n=4) if len(l) > 1 else [l[0]] * 3
    print(f"  {k}: {len(l)} shots, median {st.median(l):.2f}, p25 {qq[0]:.2f}, p75 {qq[2]:.2f}")
first3 = [r[4] for r, e in zip(rows, [x for x in edl if x["cat"] == "3d"]) if e["start"] < 180]
print("  first 3 min:", len(first3), "median", round(st.median(first3), 2))
print("moves:", dict(collections.Counter(r[1].split("_")[0] for r in rows)))
for r in rows:
    if r[4] < 1.2 or (r[3] and (r[4] / r[3] > 2 or r[4] / r[3] < 0.5)):
        print("  off", r)
