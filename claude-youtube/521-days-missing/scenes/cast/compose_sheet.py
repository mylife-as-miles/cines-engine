"""Lay the sheet.py renders out as cast sheets (system Python with Pillow):

    python3 compose_sheet.py <renders_dir> <out_dir>

Writes, per look (editor, stone): cast-film-<look>.png (each character at the film's angle) and
cast-reference-<look>.png (front views; the teen only as a silhouette), plus cast-checks.png (face and hand checks).
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ORDER = [("teen", "sit_floor"), ("teen", "stand"), ("parent", "call_hold"), ("parent", "stand"),
         ("agent_a", "seated"), ("agent_b", "stand"), ("agent_c", "stand"), ("deputy", "seated"), ("mother", "stand")]
FILM = {("teen", "sit_floor"): ["film_call", "film_call_wide"], ("agent_a", "seated"): ["film", "over"]}
CHECKS = [("teen", "sit_floor", "face_call"), ("teen", "sit_floor", "face_call_wide"), ("teen", "sit_floor", "hands_over"),
          ("teen", "stand", "face_film"), ("parent", "call_hold", "hands_film"), ("parent", "call_hold", "hands_ref"),
          ("parent", "stand", "hand_ref")]
BG = (24, 24, 26)
FG = (215, 215, 210)


def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def tile(path, h, label):
    im = Image.open(path).convert("RGB")
    im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    t = Image.new("RGB", (im.width, h + 34), BG)
    t.paste(im, (0, 0))
    ImageDraw.Draw(t).text((8, h + 7), label, fill=FG, font=font(17))
    return t


def sheet(tiles, out, per_row=5, title=""):
    if not tiles:
        return
    rows = [tiles[i:i + per_row] for i in range(0, len(tiles), per_row)]
    W = max(sum(t.width for t in r) + 12 * (len(r) + 1) for r in rows)
    H = 52 + sum(max(t.height for t in r) + 12 for r in rows) + 12
    S = Image.new("RGB", (W, H), BG)
    ImageDraw.Draw(S).text((12, 14), title, fill=FG, font=font(22))
    y = 52
    for r in rows:
        x = 12
        for t in r:
            S.paste(t, (x, y))
            x += t.width + 12
        y += max(t.height for t in r) + 12
    S.save(out)
    print("SHEET", out, S.size)


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    p = lambda cid, pose, look, shot: os.path.join(src, f"{cid}-{pose}-{look}-{shot}.png")  # noqa: E731
    for look in ("editor", "stone"):
        film, ref = [], []
        for cid, pose in ORDER:
            for shot in FILM.get((cid, pose), ["film"]):
                if os.path.exists(p(cid, pose, look, shot)):
                    film.append(tile(p(cid, pose, look, shot), 560, f"{cid} · {pose} · {shot}"))
            front = p(cid, pose, "silhouette", "front") if cid == "teen" else p(cid, pose, look, "front")
            if os.path.exists(front):
                ref.append(tile(front, 560, f"{cid} · {pose} · front" + (" (silhouette)" if cid == "teen" else "")))
        sheet(film, os.path.join(out, f"cast-film-{look}.png"), 6, f"521 Days Missing · cast at the film's angles · {look} look")
        sheet(ref, os.path.join(out, f"cast-reference-{look}.png"), 5,
              f"521 Days Missing · front reference (author only) · {look} look")
    checks = [tile(p(c, po, "editor", s), 420, f"{c} · {po} · {s}") for c, po, s in CHECKS
              if os.path.exists(p(c, po, "editor", s))]
    sheet(checks, os.path.join(out, "cast-checks.png"), 4, "521 Days Missing · face and hand checks (editor look)")


if __name__ == "__main__":
    main()
