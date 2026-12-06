#!/usr/bin/env python3
"""Build labelled contact sheets of saved thumbnails for internal review.

Reads research/thumbs/<id>.jpg for the videos in research/notes.json (or the
deep candidates) and writes research/thumbs/sheet_NN.jpg, 3 columns by 4 rows,
each labelled with the channel, the multiplier and the title. Everything stays
in the gitignored thumbs/ folder.

Usage: python3 tools/contact_sheet.py [--cols 3] [--rows 4]
"""
import argparse
import json

from PIL import Image, ImageDraw, ImageFont

from yt import RAW, RESEARCH, THUMBS

W, H, LABEL = 320, 180, 34


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--rows", type=int, default=4)
    args = ap.parse_args()

    rows = {r["video_id"]: r for r in json.loads((RESEARCH / "outliers.json").read_text())}
    notes = RESEARCH / "notes.json"
    ids = [k for k in json.loads(notes.read_text()) if not k.startswith("_")] if notes.exists() else []
    if not ids:
        ids = [r["video_id"] for r in json.loads((RAW / "deep_candidates.raw.json").read_text())]
    ids = [v for v in ids if (THUMBS / f"{v}.jpg").exists()]
    per = args.cols * args.rows
    f1, f2 = font(13), font(11)
    for s in range(0, len(ids), per):
        chunk = ids[s:s + per]
        sheet = Image.new("RGB", (args.cols * W, args.rows * (H + LABEL)), "white")
        d = ImageDraw.Draw(sheet)
        for k, vid in enumerate(chunk):
            x, y = (k % args.cols) * W, (k // args.cols) * (H + LABEL)
            im = Image.open(THUMBS / f"{vid}.jpg").convert("RGB").resize((W, H))
            sheet.paste(im, (x, y))
            r = rows.get(vid, {})
            d.text((x + 4, y + H + 2), f"{s + k + 1}. {r.get('channel', '?')}  {r.get('multiplier', '?')}x",
                   fill="black", font=f1)
            d.text((x + 4, y + H + 18), (r.get("title") or vid)[:52], fill="#333", font=f2)
        out = THUMBS / f"sheet_{s // per + 1:02d}.jpg"
        sheet.save(out, quality=85)
        print(out)


if __name__ == "__main__":
    main()
