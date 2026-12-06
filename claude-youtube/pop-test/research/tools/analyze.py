#!/usr/bin/env python3
"""Step 2: compute local baselines, multipliers and flags; write the database.

Reads research/raw/<slug>.raw.json (from fetch_channels.py), the optional
research/raw/details.raw.json (from fetch_details.py: exact dates for the
deep-noted videos) and research/notes.json (hand-written deep notes, tracked in
git). Writes research/outliers.csv, research/outliers.json and
research/channels.json.

Method
- Upload order: the /videos tab order, newest first (Shorts live on their own
  tab, so they are not here; anything 60 s or shorter is dropped as a safety net,
  as is anything with no view count, such as an upcoming premiere).
- Young: one of the channel's newest 10 uploads (unless it is over a year old,
  which happens on channels that post rarely), or anything under 60 days old by
  the approximate date. Young videos get a multiplier but are not ranked, and
  they are left out of other videos' baselines because their views are still
  climbing.
- Local baseline: the median views of the 20 nearest non-young neighbours in
  upload order, 10 on each side; at either end of the sample the window
  extends on the other side to keep 20.
- Multiplier = views / local baseline.
- Flag: >=25x exceptional, >=10x strong, >=3x outlier.

Usage: python3 tools/analyze.py [--top 15]   (--top prints each channel's best)
"""
import argparse
import csv
import json
import re
import statistics
from datetime import date, datetime, timezone

from yt import RAW, RESEARCH, channel_list, is_video_id, slug

NEWEST_YOUNG = 10
YOUNG_DAYS = 60
OLD_ENOUGH_DAYS = 365
HALF_WINDOW = 10
MIN_DURATION = 61

PSYCH_WORDS = re.compile(
    r"\b(brain|mind|minds|mental|psycholog\w*|memor\w*|anxi\w*|depress\w*|emotion\w*|feel\w*|"
    r"think\w*|thought\w*|personalit\w*|habit\w*|sleep\w*|dream\w*|love|lonel\w*|happ\w*|"
    r"sad\w*|procrastinat\w*|attention|behavio\w*|bias\w*|decision\w*|conscious\w*|trauma\w*|"
    r"stress\w*|motivat\w*|fear\w*|addict\w*|narciss\w*|introvert\w*|extrovert\w*|ego|self|"
    r"yourself|identity|lie|lies|lying|liar\w*|jealous\w*|regret\w*|nostalgi\w*|boredom|bored|"
    r"burnout|overthink\w*|social|friend\w*|relationship\w*|attract\w*|confiden\w*|"
    r"intelligen\w*|iq|shame|guilt\w*|anger|angry|kindness|empath\w*|meaning|"
    r"meaningless\w*|purpose|nihilis\w*|stoic\w*|philosoph\w*|psychopath\w*|"
    r"manipulat\w*|toxic|cognitive|perception|percei\w*|consciousness|free will)\b", re.I)

COLUMNS = ["channel", "handle", "video_id", "url", "title", "views", "local_baseline",
           "multiplier", "flag", "duration_s", "young",
           "notes_appeal", "notes_hook", "notes_topic", "notes_transfer", "notes_production",
           # extras, after the requested columns
           "upload_date", "date_source", "upload_index", "channel_category", "channel_set",
           "rank_overall", "rank_in_channel", "psych_keyword", "deep_note"]

NOTE_FIELDS = ["appeal", "hook", "topic", "transfer", "production"]


def flag_for(m):
    if m is None:
        return ""
    if m >= 25:
        return "exceptional"
    if m >= 10:
        return "strong"
    if m >= 3:
        return "outlier"
    return ""


def days_between(yyyymmdd, fetched):
    if not yyyymmdd:
        return None
    d = datetime.strptime(yyyymmdd, "%Y%m%d").date()
    return (fetched - d).days


def load_json(path, default):
    return json.loads(path.read_text()) if path.exists() else default


def channel_rows(ch, info, details, notes):
    fetched = date.fromisoformat(info.get("_fetched", date.today().isoformat()))
    vids, dropped = [], {"no_views": 0, "short": 0}
    for e in info.get("entries") or []:
        if len(vids) == 150:
            break
        if e.get("view_count") is None:
            dropped["no_views"] += 1
            continue
        if e.get("duration") is not None and e["duration"] < MIN_DURATION:
            dropped["short"] += 1
            continue
        if not e.get("upload_date") and e.get("timestamp"):
            # approximate_date gives a timestamp parsed from "3 weeks ago"
            e["upload_date"] = datetime.fromtimestamp(e["timestamp"], timezone.utc).strftime("%Y%m%d")
        vids.append(e)

    for i, e in enumerate(vids):
        age = days_between(e.get("upload_date"), fetched)
        e["_age"] = age
        e["_young"] = bool((i < NEWEST_YOUNG and (age is None or age < OLD_ENOUGH_DAYS))
                           or (age is not None and age < YOUNG_DAYS))

    mature = [i for i, e in enumerate(vids) if not e["_young"]]
    rows = []
    for i, e in enumerate(vids):
        newer = [j for j in mature if j < i][-HALF_WINDOW * 2:]
        older = [j for j in mature if j > i][:HALF_WINDOW * 2]
        take_new = min(len(newer), max(HALF_WINDOW, 2 * HALF_WINDOW - len(older)))
        take_old = min(len(older), 2 * HALF_WINDOW - take_new)
        neigh = (newer[len(newer) - take_new:] if take_new else []) + older[:take_old]
        base = statistics.median(vids[j]["view_count"] for j in neigh) if neigh else None
        mult = round(e["view_count"] / base, 2) if base else None
        det = details.get(e["id"], {})
        note = notes.get(e["id"], {})
        rows.append({
            "channel": ch["name"],
            "handle": info.get("uploader_id"),
            "video_id": e["id"],
            "url": f"https://www.youtube.com/watch?v={e['id']}",
            "title": det.get("title") or e.get("title"),
            "views": e["view_count"],
            "local_baseline": int(base) if base is not None else None,
            "multiplier": mult,
            "flag": flag_for(mult),
            "duration_s": int(e["duration"]) if e.get("duration") is not None else None,
            "young": e["_young"],
            **{f"notes_{k}": note.get(k, "") for k in NOTE_FIELDS},
            "upload_date": det.get("upload_date") or e.get("upload_date"),
            "date_source": "exact" if det.get("upload_date") else "approx",
            "upload_index": i,
            "channel_category": ch["category"],
            "channel_set": ch["set"],
            "rank_overall": None,
            "rank_in_channel": None,
            "psych_keyword": bool(PSYCH_WORDS.search(e.get("title") or "")),
            "deep_note": bool(note),
        })
    return rows, dropped, fetched


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=0, help="print each channel's top N")
    args = ap.parse_args()

    details = load_json(RAW / "details.raw.json", {})
    notes = {k: v for k, v in load_json(RESEARCH / "notes.json", {}).items()
             if is_video_id(k)}
    all_rows, channels = [], []
    for ch in channel_list():
        path = RAW / f"{slug(ch['name'])}.raw.json"
        if not path.exists():
            print(f"missing {path.name}; run fetch_channels.py")
            continue
        info = json.loads(path.read_text())
        rows, dropped, fetched = channel_rows(ch, info, details, notes)
        ranked = sorted((r for r in rows if not r["young"] and r["multiplier"] is not None),
                        key=lambda r: -r["multiplier"])
        for k, r in enumerate(ranked, 1):
            r["rank_in_channel"] = k
        all_rows.extend(rows)
        views = [r["views"] for r in rows]
        dates = [r["upload_date"] for r in rows if r["upload_date"]]
        flags = [r["flag"] for r in rows if not r["young"]]
        channels.append({
            "channel": ch["name"],
            "handle": info.get("uploader_id"),
            "channel_id": info.get("channel_id"),
            "url": f"https://www.youtube.com/{info.get('uploader_id')}",
            "category": ch["category"],
            "set": ch["set"],
            "why_added": ch.get("why"),
            "sample_note": ch.get("n_why"),
            "subscribers": info.get("channel_follower_count"),
            "subscribers_source": info.get("_subs_source"),
            "videos_sampled": len(rows),
            "videos_young": sum(r["young"] for r in rows),
            "dropped": dropped,
            "median_views": int(statistics.median(views)) if views else None,
            "sample_newest_approx": max(dates) if dates else None,
            "sample_oldest_approx": min(dates) if dates else None,
            "outliers_3x": sum(f in ("outlier", "strong", "exceptional") for f in flags),
            "strong_10x": sum(f in ("strong", "exceptional") for f in flags),
            "exceptional_25x": sum(f == "exceptional" for f in flags),
            "fetched": fetched.isoformat(),
        })

    ranked = sorted((r for r in all_rows if not r["young"] and r["multiplier"] is not None),
                    key=lambda r: -r["multiplier"])
    for k, r in enumerate(ranked, 1):
        r["rank_overall"] = k

    with open(RESEARCH / "outliers.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(all_rows)
    # one video per line: compact, and a refresh diffs row by row
    (RESEARCH / "outliers.json").write_text(
        "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in all_rows) + "\n]\n")
    (RESEARCH / "channels.json").write_text(
        json.dumps(channels, indent=1, ensure_ascii=False) + "\n")

    n_flag = sum(1 for r in ranked if r["flag"])
    print(f"{len(all_rows)} videos from {len(channels)} channels; "
          f"{n_flag} ranked outliers (>=3x), "
          f"{sum(r['flag'] in ('strong', 'exceptional') for r in ranked)} >=10x, "
          f"{sum(r['flag'] == 'exceptional' for r in ranked)} >=25x; "
          f"{sum(r['deep_note'] for r in all_rows)} with deep notes")
    if args.top:
        for ch in channels:
            print(f"\n== {ch['channel']} ({ch['handle']}) subs={ch['subscribers']} "
                  f"median={ch['median_views']} n={ch['videos_sampled']} "
                  f"{ch['sample_oldest_approx']}..{ch['sample_newest_approx']}")
            rows = sorted((r for r in all_rows if r["channel"] == ch["channel"]
                           and r["multiplier"] is not None),
                          key=lambda r: -r["multiplier"])
            for r in rows[:args.top]:
                y = " YOUNG" if r["young"] else ""
                print(f"  {r['multiplier']:6.2f}x {r['views']:>11,} / {r['local_baseline']:>10,} "
                      f"{r['upload_date']} {r['video_id']} {r['title'][:80]}{y}")


if __name__ == "__main__":
    main()
