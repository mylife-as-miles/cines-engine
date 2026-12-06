"""Shared helpers for the Brain Dose outlier database.

Public pages only: no sign-in, no cookies, no account. yt-dlp is called with
--sleep-requests so paginated fetches pause between requests, and callers sleep
between channels and videos. Raw dumps go to research/raw/*.raw.json, which
research/.gitignore keeps out of git.
"""
import json
import os
import re
import subprocess
import time
from pathlib import Path

RESEARCH = Path(__file__).resolve().parent.parent
TOOLS = RESEARCH / "tools"
RAW = RESEARCH / "raw"
THUMBS = RESEARCH / "thumbs"
YTDLP = os.environ.get("YTDLP", str(Path.home() / ".local/bin/yt-dlp"))

# Politeness settings: seconds between yt-dlp's own page requests, and between
# channels / videos in our loops.
SLEEP_REQUESTS = 2.0
SLEEP_BETWEEN = 5.0


def is_video_id(key):
    """True for an 11-character YouTube ID (which may start with _ or -).

    notes.json keeps its own metadata under keys such as "_about", so code
    must not treat "starts with _" as "not a video".
    """
    return bool(re.fullmatch(r"[A-Za-z0-9_-]{11}", key))


def note_ids():
    """Video IDs that have an entry in research/notes.json, in file order."""
    path = RESEARCH / "notes.json"
    if not path.exists():
        return []
    return [k for k in json.loads(path.read_text()) if is_video_id(k)]


def channel_list():
    return json.loads((TOOLS / "channel_list.json").read_text())["channels"]


def slug(name):
    keep = "".join(c.lower() if c.isalnum() else "_" for c in name)
    return "_".join(p for p in keep.split("_") if p)


def ytdlp_json(args, timeout=900):
    """Run yt-dlp with -J (one JSON object) and return the parsed dict."""
    cmd = [YTDLP, "--no-cookies", "--no-cookies-from-browser", "--ignore-config",
           "--sleep-requests", str(SLEEP_REQUESTS), "-J", *args]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if res.returncode != 0 or not res.stdout.strip():
        raise RuntimeError(f"yt-dlp failed ({res.returncode}): {res.stderr.strip()[-600:]}")
    return json.loads(res.stdout)


def flat_videos(channel_url, n):
    """Flat listing of a channel's /videos tab (long-form uploads, newest first).

    youtubetab:approximate_date turns the tab's "3 weeks ago" text into an
    approximate upload_date without one request per video.
    """
    return ytdlp_json(["--flat-playlist", "--playlist-end", str(n),
                       "--extractor-args", "youtubetab:approximate_date",
                       channel_url.rstrip("/") + "/videos"])


def pause(seconds=SLEEP_BETWEEN):
    time.sleep(seconds)
