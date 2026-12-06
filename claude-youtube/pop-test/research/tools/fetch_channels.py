#!/usr/bin/env python3
"""Step 1: fetch the last ~150 long-form uploads of each channel (flat mode).

One channel at a time, with yt-dlp pausing between its page requests and a
pause between channels. Each channel's flat listing is saved to
research/raw/<slug>.raw.json (gitignored). Channels already fetched are skipped
unless --force is given, so an interrupted run can resume.

If yt-dlp's listing has no subscriber count, the public channel page is read
once (no cookies) and the "@handle • 13.2M subscribers" header line parsed.

Usage:
  python3 tools/fetch_channels.py            # all channels, resume
  python3 tools/fetch_channels.py --force    # refetch everything
  python3 tools/fetch_channels.py --only Psych2Go "Mark Rober"
  python3 tools/fetch_channels.py --n 150
"""
import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import date

from yt import RAW, channel_list, flat_videos, pause, slug

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")


def parse_count(text):
    text = text.replace(",", "").strip()
    mult = {"K": 1e3, "M": 1e6, "B": 1e9}.get(text[-1:].upper(), 1)
    num = text[:-1] if mult != 1 else text
    return int(round(float(num) * mult))


def subs_from_page(url, handle):
    """Read the subscriber count from the public channel page header."""
    res = subprocess.run(["curl", "-s", "--max-time", "60", "-A", UA,
                          "-H", "Accept-Language: en-US,en;q=0.9", url],
                         capture_output=True, text=True, timeout=90)
    html = res.stdout
    pairs = re.findall(r'(@[^"\s⁩]+)⁩? • ⁨([\d.,]+[KMB]?) subscribers', html)
    for h, n in pairs:
        if handle and h.lower() == handle.lower():
            return parse_count(n), n
    counts = Counter(re.findall(r'([\d.,]+[KMB]?) subscribers', html))
    if counts:
        n = counts.most_common(1)[0][0]
        return parse_count(n), n
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=150)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    RAW.mkdir(exist_ok=True)

    todo = [c for c in channel_list() if not args.only or c["name"] in args.only]
    first = True
    for ch in todo:
        path = RAW / f"{slug(ch['name'])}.raw.json"
        if path.exists() and not args.force:
            print(f"skip  {ch['name']} (already fetched)")
            continue
        if not first:
            pause()
        first = False
        try:
            # a channel can ask for a deeper listing ("n" in channel_list.json),
            # e.g. when most of its uploads show no public view count
            info = flat_videos(ch["url"], max(args.n, ch.get("n", 0)))
        except Exception as e:  # noqa: BLE001
            print(f"FAIL  {ch['name']}: {e}", file=sys.stderr)
            continue
        info["_fetched"] = date.today().isoformat()
        info["_subs_source"] = "yt-dlp" if info.get("channel_follower_count") else None
        if not info.get("channel_follower_count"):
            pause(3)
            subs, text = subs_from_page(ch["url"], info.get("uploader_id"))
            if subs:
                info["channel_follower_count"] = subs
                info["_subs_source"] = f"channel page ({text})"
            else:
                info["_subs_source"] = "not shown on the public channel page (hidden)"
        path.write_text(json.dumps(info, ensure_ascii=False))
        n = len(info.get("entries") or [])
        print(f"OK    {ch['name']:<20} {n} videos, subs={info.get('channel_follower_count')}", flush=True)


if __name__ == "__main__":
    main()
