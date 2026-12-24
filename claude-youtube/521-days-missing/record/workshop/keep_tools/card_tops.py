"""Top of each card page (px, 1080 frame) against the frame top and any top-centre super in the same shot."""
import json, sys
from urllib.parse import parse_qs
e = json.load(open(sys.argv[1]))
def style(L, k):
    if L["rec"]: return 44 * k
    return (128 if L["key"] else 64) * k
def gap(p, c, k):
    return .95 * style(c, k) + .24 * style(p, k) + (4 if (c["key"] or p["key"]) else 12)
rows = []
for s in e["shots"]:
    src = s.get("src") or s.get("source") or {}
    for c in src.get("cards", []):
        pl = c["plan"]; k = pl.get("scale", 1.0); ya = pl.get("ya", 700)
        for seg in sorted({L["seg"] for L in pl["lines"]}):
            ls = [L for L in pl["lines"] if L["seg"] == seg]
            h = sum(gap(ls[i - 1], ls[i], k) for i in range(1, len(ls)))
            top = ya - h - 0.72 * style(ls[0], k)
            sup = []
            for t in src.get("type", []):
                hs = t.get("hash", "") if isinstance(t, dict) else ""
                q = parse_qs(hs)
                if q.get("pos", [""])[0] == "tc":
                    sup.append(float(q.get("y", ["0.16"])[0]) * 1080)
                if isinstance(t, dict) and t.get("mode") == "chapter":
                    sup.append(207)
            rows.append((round(top), s["id"], c["seg"], seg, len(ls), ya, sup))
bad = [r for r in rows if r[0] < 120 or any(r[0] < b + 40 for b in r[6])]
print(len(rows), "card pages;", len(bad), "flagged (top under 120 px, or under 40 px below a super's baseline)")
for r in sorted(bad): print(" top %4d  %-7s %-7s page %d (%d lines, ya %d) supers %s" % r)
print("lowest five tops:", sorted(rows)[:5])
