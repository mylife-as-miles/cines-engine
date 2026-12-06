#!/usr/bin/env python3
"""Step 4: fetch description, exact date and thumbnail for the deep-note videos.

One video at a time with a pause between, metadata only (--skip-download: no
video or audio is downloaded). The thumbnail (mqdefault, 320x180) is saved to
research/thumbs/<id>.jpg for internal review; that folder is gitignored.

Video IDs come from the command line, or from research/notes.json, or from
research/raw/deep_candidates.raw.json (in that order of preference). Results
are merged into research/raw/details.raw.json, and IDs already there are
skipped, so the script can resume.

Usage:
  python3 tools/fetch_details.py                # notes.json or candidates
  python3 tools/fetch_details.py ID1 ID2 ...
  python3 tools/fetch_details.py --no-thumbs
"""
import argparse
import json
import subprocess
import sys

from yt import RAW, RESEARCH, THUMBS, pause, ytdlp_json

KEEP = ("title", "upload_date", "view_count", "like_count", "comment_count",
        "duration", "channel", "categories", "tags")


def ids_to_fetch(cli_ids):
    if cli_ids:
        return cli_ids
    notes = RESEARCH / "notes.json"
    if notes.exists():
        ids = [k for k in json.loads(notes.read_text()) if not k.startswith("_")]
        if ids:
            return ids
    cand = RAW / "deep_candidates.raw.json"
    if cand.exists():
        return [r["video_id"] for r in json.loads(cand.read_text())]
    sys.exit("no IDs: pass them, or run select_deep.py first")


def fetch_thumb(vid):
    THUMBS.mkdir(exist_ok=True)
    dest = THUMBS / f"{vid}.jpg"
    if dest.exists():
        return True
    res = subprocess.run(["curl", "-s", "-f", "--max-time", "30", "-o", str(dest),
                          f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg"])
    return res.returncode == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--no-thumbs", action="store_true")
    args = ap.parse_args()

    path = RAW / "details.raw.json"
    details = json.loads(path.read_text()) if path.exists() else {}
    todo = [v for v in ids_to_fetch(args.ids) if v not in details]
    print(f"{len(todo)} to fetch ({len(details)} already cached)")
    for k, vid in enumerate(todo):
        if k:
            pause(4)
        try:
            info = ytdlp_json(["--skip-download", "--no-playlist",
                               f"https://www.youtube.com/watch?v={vid}"], timeout=300)
        except Exception as e:  # noqa: BLE001
            print(f"FAIL {vid}: {e}", file=sys.stderr)
            continue
        rec = {k2: info.get(k2) for k2 in KEEP}
        rec["tags"] = (rec.get("tags") or [])[:15]
        rec["description"] = (info.get("description") or "")[:2000]
        rec["chapters"] = [c.get("title") for c in info.get("chapters") or []]
        details[vid] = rec
        path.write_text(json.dumps(details, indent=1, ensure_ascii=False))
        thumb = "" if args.no_thumbs else (" thumb" if fetch_thumb(vid) else " (no thumb)")
        print(f"OK {vid} {rec['upload_date']} {rec['view_count']:,} {rec['title'][:70]}{thumb}",
              flush=True)


if __name__ == "__main__":
    main()
