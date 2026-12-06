#!/usr/bin/env python3
"""Step 3: propose the videos that get deep notes (about 40).

Rule: ranked (non-young) outliers only, at most 6 per channel. Each is scored
log(multiplier) x a channel weight, so psychology, philosophy and essay channels
lead: lane 1.0, adjacent (science, animation) 0.6, packaging 0.5. TED-Ed and Big
Think count only titles with a psychology keyword, since their lane value is
their psychology strand. The two packaging channels are guaranteed 3 picks each
so the packaging lesson has material. The proposal is a starting point: the
final set is whatever has an entry in research/notes.json.

Reads research/outliers.json (run analyze.py first). Writes
research/raw/deep_candidates.raw.json and prints the list.

Usage: python3 tools/select_deep.py [--n 40] [--cap 6]
"""
import argparse
import json
import math

from yt import RAW, RESEARCH, channel_list

WEIGHT = {"lane": 1.0, "adjacent": 0.6, "packaging": 0.5}
PSYCH_ONLY = {"TED-Ed", "Big Think"}
PACKAGING_MIN = 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--cap", type=int, default=6)
    args = ap.parse_args()

    deep = {c["name"]: c["deep"] for c in channel_list()}
    rows = json.loads((RESEARCH / "outliers.json").read_text())
    pool = [r for r in rows if not r["young"] and r["multiplier"] and r["multiplier"] >= 3
            and (r["channel"] not in PSYCH_ONLY or r["psych_keyword"])]
    for r in pool:
        r["_score"] = math.log(r["multiplier"]) * WEIGHT[deep[r["channel"]]]
    pool.sort(key=lambda r: -r["_score"])

    picked, per = [], {}
    for ch in [c for c, d in deep.items() if d == "packaging"]:
        for r in [r for r in pool if r["channel"] == ch][:PACKAGING_MIN]:
            picked.append(r)
            per[ch] = per.get(ch, 0) + 1
    for r in pool:
        if len(picked) >= args.n:
            break
        if r in picked or per.get(r["channel"], 0) >= args.cap:
            continue
        picked.append(r)
        per[r["channel"]] = per.get(r["channel"], 0) + 1

    picked.sort(key=lambda r: (r["channel"], -r["multiplier"]))
    out = [{k: r[k] for k in ("channel", "video_id", "title", "views", "local_baseline",
                               "multiplier", "flag", "upload_date")} for r in picked]
    (RAW / "deep_candidates.raw.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for r in out:
        print(f"{r['channel']:<20} {r['multiplier']:6.2f}x {r['video_id']} {r['title'][:85]}")
    print(f"\n{len(out)} candidates; per channel: {per}")


if __name__ == "__main__":
    main()
