#!/usr/bin/env python3
"""Step 0: check every channel in channel_list.json resolves before fetching.

For each channel (one at a time, pausing between them) this fetches the first
three entries of the /videos tab and records the channel's name, ID, @handle,
subscriber count and three recent titles, so a wrong channel is easy to spot.

Writes research/raw/verify.raw.json. Usage: python3 tools/verify_channels.py
"""
import json
import sys
from datetime import date

from yt import RAW, channel_list, flat_videos, pause


def main():
    RAW.mkdir(exist_ok=True)
    out, failed = [], []
    chans = channel_list()
    for i, ch in enumerate(chans):
        if i:
            pause()
        try:
            info = flat_videos(ch["url"], 3)
        except Exception as e:  # noqa: BLE001 - report and continue
            print(f"FAIL  {ch['name']:<20} {e}", file=sys.stderr)
            failed.append(ch["name"])
            continue
        rec = {
            "name": ch["name"],
            "resolved_title": info.get("channel") or info.get("uploader"),
            "channel_id": info.get("channel_id"),
            "handle": info.get("uploader_id"),
            "subscribers": info.get("channel_follower_count"),
            "recent_titles": [e.get("title") for e in info.get("entries", [])],
            "checked": date.today().isoformat(),
        }
        out.append(rec)
        print(f"OK    {ch['name']:<20} -> {rec['resolved_title']} {rec['handle']} "
              f"subs={rec['subscribers']} | {' / '.join(rec['recent_titles'])[:110]}")
    (RAW / "verify.raw.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    if failed:
        print("Failed:", ", ".join(failed), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
