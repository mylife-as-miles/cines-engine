#!/usr/bin/env python3
"""Crownfall: King of Kings, RUN:TIME cut. Put the previs frames together.

    python3 tools/previs/assemble.py                 # everything below, in this order
    python3 tools/previs/assemble.py previs          # out/previs/crownfall_previs.mp4      the gray-box 3D previs
    python3 tools/previs/assemble.py storyboard      # out/previs/crownfall_storyboard.mp4  the same cut as drawn panels, on 3s
    python3 tools/previs/assemble.py sheet           # out/previs/storyboard_sheet.jpg      all 16 panels and the title
    python3 tools/previs/assemble.py contact         # out/previs/check_final_*.jpg         start / middle / end of every shot, from the two mp4s

Reads out/previs/frames/<shot>/NNNN.jpg (made by previs.py), out/title/title.png and out/music/music_edit.wav.
Both films are 1280x720, 24 fps, 90.0 s (2,160 frames), with the author's song. The picture is 2.35:1 and
nothing is written inside it: shot name, lens, move, time and the spoken lines stand below it.
A shot rendered with --step N is held on its last rendered frame, so the cut times never move.
Deterministic: the same frames give the same files.
"""
import bisect
import glob
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from shots import FILM, FPS, H, LINES, SHOTS, W, shot_at  # noqa: E402

OUT = os.path.join(ROOT, "out", "previs")
FR = os.path.join(OUT, "frames")
SONG = os.path.join(ROOT, "out", "music", "music_edit.wav")
TITLE = os.path.join(ROOT, "out", "title", "title.png")
CW, CH = 1280, 720
NF = int(round(FILM * FPS))

DJ = "/usr/share/fonts/truetype/dejavu/"
LB = "/usr/share/fonts/truetype/liberation/"
SANS, BOLD, MONO = DJ + "DejaVuSans.ttf", DJ + "DejaVuSans-Bold.ttf", DJ + "DejaVuSansMono-Bold.ttf"
SERIF_BI = LB + "LiberationSerif-BoldItalic.ttf"
EMBER, BONE, RED = (244, 180, 119), (240, 236, 226), (121, 30, 23)
_fonts = {}


def font(path, size):
    if (path, size) not in _fonts:
        _fonts[(path, size)] = ImageFont.truetype(path, size)
    return _fonts[(path, size)]


def fit(d, text, path, size, maxw, smallest=14):
    """The largest size up to `size` at which the text fits in maxw."""
    while size > smallest and d.textlength(text, font=font(path, size)) > maxw:
        size -= 1
    return font(path, size)


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def tc(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def tc_short(t):
    return f"{int(t // 60)}:{t % 60:02.0f}" if abs(t - round(t)) < 1e-6 else f"{int(t // 60)}:{t % 60:04.1f}"


def line_at(t):
    for ln in LINES:
        if ln[0] - 1e-6 <= t < ln[1] - 1e-6:
            return ln
    return None


# ---------------------------------------------------------------- frames
_have = {}
_title = None


def picture(code, i):
    """Frame i of a shot (the last rendered frame at or before i), or the title card. RGB, W x H."""
    global _title
    if code == "T":
        if _title is None:
            im = Image.open(TITLE).convert("RGB")
            k = min(W / im.width, H / im.height)
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
            _title = Image.new("RGB", (W, H), (8, 8, 8))
            _title.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
        return _title
    if code not in _have:
        _have[code] = sorted(int(os.path.basename(f)[:4]) for f in glob.glob(os.path.join(FR, code, "[0-9]*.jpg")))
        if not _have[code]:
            raise SystemExit(f"no frames for {code}: run  previs.py --shot {code}")
    hv = _have[code]
    k = max(0, bisect.bisect_right(hv, i) - 1)
    return Image.open(os.path.join(FR, code, f"{hv[k]:04d}.jpg")).convert("RGB")


def film_frame(f):
    """Film frame number -> (shot, frame within the shot, film time)."""
    t = f / FPS
    s = shot_at(t)
    return s, f - int(round(s["start"] * FPS)), t


def encoder(path):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{CW}x{CH}", "-r", str(FPS), "-i", "-",
           "-i", SONG, "-map", "0:v", "-map", "1:a",
           "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(FPS),
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-t", f"{FILM:.3f}", "-movflags", "+faststart", path]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def time_bar(d, x0, x1, y, h, t, track, fill, tick):
    d.rectangle([x0, y, x1, y + h - 1], fill=track)
    d.rectangle([x0, y, x0 + (x1 - x0) * min(1.0, t / FILM), y + h - 1], fill=fill)
    for s in SHOTS[1:]:
        x = x0 + (x1 - x0) * s["start"] / FILM
        big = s["code"] in ("B2-1", "T")
        d.rectangle([x - 1, y - (4 if big else 1), x, y + h + (3 if big else 0)], fill=tick)


# ---------------------------------------------------------------- the 3D previs
def previs_bar(s, ln):
    bar = Image.new("RGB", (CW, CH - H), (14, 14, 15))
    d = ImageDraw.Draw(bar)
    code = "TITLE" if s["code"] == "T" else s["code"]
    f1 = font(BOLD, 36)
    d.text((24, 12), code, font=f1, fill=EMBER)
    if s["code"] != "T":
        d.text((24 + d.textlength(code, font=f1) + 20, 12), s["name"], font=f1, fill=BONE)
    txt = (f"{s['lens']} mm  ·  " if s["lens"] else "") + s["cam"]
    d.text((24, 62), txt, font=fit(d, txt, SANS, 27, CW - 48), fill=(182, 186, 190))
    if ln:
        fw = font(BOLD, 20)
        who = ln[2].upper()
        d.text((24, 117), who, font=fw, fill=(150, 154, 158))
        x = 24 + d.textlength(who, font=fw) + 18
        d.text((x, 103), ln[3], font=fit(d, ln[3], SERIF_BI, 36, CW - 24 - x), fill=(246, 228, 186))
    return bar


def make_previs():
    path = os.path.join(OUT, "crownfall_previs.mp4")
    enc = encoder(path)
    bars = {}
    fm = font(MONO, 30)
    for f in range(NF):
        s, i, t = film_frame(f)
        ln = line_at(t)
        key = (s["code"], ln[0] if ln else None)
        if key not in bars:
            bars[key] = previs_bar(s, ln)
        fr = Image.new("RGB", (CW, CH), (14, 14, 15))
        fr.paste(picture(s["code"], i), (0, 0))
        fr.paste(bars[key], (0, H))
        d = ImageDraw.Draw(fr)
        txt = f"{tc(t)} / 1:30"
        d.text((CW - 24 - d.textlength(txt, font=fm), H + 15), txt, font=fm, fill=(214, 216, 220))
        time_bar(d, 24, CW - 24, H + 158, 6, t, (52, 52, 56), EMBER, (14, 14, 15))
        enc.stdin.write(fr.tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit("ffmpeg failed")
    print(path)


# ---------------------------------------------------------------- the drawn panels
PAPER = np.array([239, 232, 216], np.float32)
INK = np.array([30, 27, 30], np.float32)
_tex = {}


def _textures(w, h):
    if (w, h) not in _tex:
        rng = np.random.default_rng(7)
        yy, xx = np.mgrid[0:h, 0:w]
        _tex[(w, h)] = (rng.normal(0, 2.0, (h, w, 1)).astype(np.float32),
                        (((xx + yy) % 7) < 2).astype(np.float32), (((xx - yy) % 6) < 2).astype(np.float32))
    return _tex[(w, h)]


def _grad(c):
    gx, gy = np.zeros_like(c), np.zeros_like(c)
    gx[:, 1:-1] = c[:, 2:] - c[:, :-2]
    gy[1:-1, :] = c[2:, :] - c[:-2, :]
    return np.hypot(gx, gy)


def ink(pic, night, seed, w, h):
    """A previs frame as a board panel: an ink line on the edges, pencil tone in four steps with hatching,
    and the bible's red, green and fire kept as flat washes. `seed` moves the line a pixel so held drawings boil."""
    grain, h1, h2 = _textures(w, h)
    im = pic.resize((w, h), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255.0
    gain = 2.3 if night else 1.0                      # lift the night so its edges can be found
    tgain = 1.7 if night else 1.0                     # and less for its tone: the ground stays a mid grey, the sky dark
    lum = np.clip((a @ np.array([0.299, 0.587, 0.114], np.float32)) * tgain, 0, 1) ** (0.85 if night else 1.0)
    lb = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.3)), np.float32) / 255.0
    t1, t2, t3 = 0.14, 0.34, 0.60
    mid, dark = (0.60, 0.34) if night else (0.66, 0.46)          # the night's darkest tone is darker: it should read as night
    tone = np.where(lb > t3, 1.0, np.where(lb > t2, 0.84, np.where(lb > t1, mid, dark)))
    r = seed % 5
    h1r, h2r = np.roll(h1, r, 1), np.roll(h2, r, 1)
    tone = tone - np.where((lb <= t2) & (lb > t1), h1r * 0.15, 0.0) - np.where(lb <= t1, np.maximum(h1r, h2r) * 0.2, 0.0)
    out = PAPER * tone[..., None]
    mx, mn = a.max(2), a.min(2)
    sat = (mx - mn) / np.maximum(mx, 1e-3)
    k = np.clip((sat - 0.40) / 0.25, 0, 1) * np.clip((mx - 0.10) / 0.15, 0, 1) * 0.82
    hue = a / np.maximum(mx[..., None], 1e-3)
    wash = PAPER * (0.30 + 0.70 * hue) * (0.6 + 0.4 * np.clip(mx * gain * 1.4, 0, 1))[..., None]
    out = out + (wash - out) * k[..., None]
    ab = np.clip(np.asarray(im.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255.0 * gain, 0, 1)
    mag = np.max(np.stack([_grad(ab[..., c]) for c in range(3)], 0), 0)
    ln = np.clip((mag - 0.05) / 0.09, 0, 1)
    ln = np.asarray(Image.fromarray((ln * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.7)),
                    np.float32) / 255.0
    ln = np.roll(ln, ((seed * 7) % 3 - 1, (seed * 5) % 3 - 1), (0, 1))
    out = out + (INK - out) * (ln[..., None] * 0.92)
    return Image.fromarray(np.clip(out + grain, 0, 255).astype(np.uint8), "RGB")


def panel(s, i, w, h, seed):
    pic = picture(s["code"], i)
    if s["code"] == "T":
        return pic.resize((w, h), Image.LANCZOS)        # the film's own title card, as it is
    return ink(pic, s["code"].startswith("B1"), seed, w, h)


PW, PH, PX, PY = 1060, 451, 110, 12


def board_page(s, ln):
    """The page for one shot: paper, the caption block under the panel (the panel itself is pasted per drawing)."""
    pg = Image.new("RGB", (CW, CH), tuple(int(v) for v in PAPER))
    d = ImageDraw.Draw(pg)
    n = SHOTS.index(s) + 1
    code = "TITLE" if s["code"] == "T" else s["code"]
    f1 = font(BOLD, 36)
    y = PY + PH + 12
    d.text((PX, y), code, font=f1, fill=RED)
    if s["code"] != "T":
        d.text((PX + d.textlength(code, font=f1) + 20, y), s["name"], font=f1, fill=(30, 27, 30))
    rt = f"panel {n} of {len(SHOTS)}   ·   {tc_short(s['start'])}–{tc_short(s['start'] + s['dur'])}"
    fr = font(SANS, 22)
    d.text((PX + PW - d.textlength(rt, font=fr), y + 12), rt, font=fr, fill=(96, 90, 84))
    txt = (f"{s['lens']} mm  ·  " if s["lens"] else "") + s["cam"]
    d.text((PX, y + 48), txt, font=fit(d, txt, BOLD, 25, PW), fill=(70, 66, 64))
    size = 25
    while True:
        fw = font(SANS, size)
        lines = wrap(d, s["what"], fw, PW)
        if len(lines) <= 2 or size <= 18:
            break
        size -= 1
    for j, t in enumerate(lines[:2]):
        d.text((PX, y + 84 + j * (size + 6)), t, font=fw, fill=(40, 37, 38))
    if ln:
        fwho = font(BOLD, 20)
        who = ln[2].upper()
        d.text((PX, y + 163), who, font=fwho, fill=(96, 90, 84))
        x = PX + d.textlength(who, font=fwho) + 18
        d.text((x, y + 149), ln[3], font=fit(d, ln[3], SERIF_BI, 36, PX + PW - x), fill=RED)
    d.rectangle([PX - 3, PY - 3, PX + PW + 2, PY + PH + 2], outline=(30, 27, 30), width=3)
    return pg


def make_storyboard():
    path = os.path.join(OUT, "crownfall_storyboard.mp4")
    enc = encoder(path)
    pages, last_key, drawn = {}, None, None
    fm = font(MONO, 20)
    for f in range(NF):
        s, i, t = film_frame(f)
        ln = line_at(t)
        key = (s["code"], ln[0] if ln else None)
        if key not in pages:
            pages[key] = board_page(s, ln)
        hold = 3 * (i // 3)                               # drawn on 3s: 8 drawings a second
        if (s["code"], hold) != last_key:
            drawn = panel(s, hold, PW, PH, hold // 3)
            last_key = (s["code"], hold)
        fr = pages[key].copy()
        fr.paste(drawn, (PX, PY))
        d = ImageDraw.Draw(fr)
        txt = f"{tc(t)} / 1:30"
        tw = d.textlength(txt, font=fm)
        d.text((PX + PW - tw, CH - 31), txt, font=fm, fill=(70, 66, 64))
        time_bar(d, PX, PX + PW - tw - 16, CH - 22, 5, t, (204, 196, 180), (30, 27, 30), tuple(int(v) for v in PAPER))
        enc.stdin.write(fr.tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit("ffmpeg failed")
    print(path)


# ---------------------------------------------------------------- the sheet
PICK = {"B1-1": 0.5, "B1-2": 0.78, "B1-3": 0.55, "B1-4": 0.45, "B1-5": 0.62, "B1-6": 0.5, "B1-7": 0.85, "B1-8": 0.42,
        "B2-1": 0.52, "B2-2": 0.8, "B2-3": 0.8, "B2-4": 0.5, "B2-5": 0.5, "B2-6": 0.5, "B2-7": 0.85, "B2-8": 0.75, "T": 0.5}


def make_sheet():
    sw, m, gap = 1600, 40, 40
    pw = (sw - 2 * m - gap) // 2
    ph = round(pw * H / W)
    rowh = ph + 10 + 36 + 30 + 32 + 20
    rows = (len(SHOTS) + 1) // 2
    head = 104
    sheet = Image.new("RGB", (sw, head + rows * rowh + 10), tuple(int(v) for v in PAPER))
    d = ImageDraw.Draw(sheet)
    d.text((m, 22), "CROWNFALL: KING OF KINGS", font=font(BOLD, 40), fill=(30, 27, 30))
    sub = "Storyboard of the 90-second cut, drawn from the 3D previs  ·  16 shots and the title"
    d.text((m, 70), sub, font=fit(d, sub, SANS, 24, sw - 2 * m), fill=(96, 90, 84))
    for n, s in enumerate(SHOTS):
        x, y = m + (n % 2) * (pw + gap), head + (n // 2) * rowh
        i = int(PICK.get(s["code"], 0.5) * s["dur"] * FPS)
        sheet.paste(panel(s, i, pw, ph, 0), (x, y))
        d.rectangle([x - 2, y - 2, x + pw + 1, y + ph + 1], outline=(30, 27, 30), width=2)
        code = "TITLE" if s["code"] == "T" else s["code"]
        f1 = font(BOLD, 30)
        d.text((x, y + ph + 8), code, font=f1, fill=RED)
        if s["code"] != "T":
            d.text((x + d.textlength(code, font=f1) + 14, y + ph + 8), s["name"], font=f1, fill=(30, 27, 30))
        rng = f"{tc_short(s['start'])}–{tc_short(s['start'] + s['dur'])}"
        fr = font(MONO, 24)
        d.text((x + pw - d.textlength(rng, font=fr), y + ph + 12), rng, font=fr, fill=(70, 66, 64))
        move = s["cam"].split("·")[-1].strip() if s["lens"] else "3.5 s, over black"
        txt = (f"{s['lens']} mm  ·  " if s["lens"] else "") + move
        d.text((x, y + ph + 47), txt, font=fit(d, txt, SANS, 24, pw), fill=(70, 66, 64))
        said = [ln for ln in LINES if s["start"] - 1e-6 <= ln[0] < s["start"] + s["dur"]]
        if said:
            txt = said[0][3].split("   ")[0] + ("  (Burn the sky!)" if "Vael" in said[0][3] else "")
            d.text((x, y + ph + 77), txt, font=fit(d, txt, SERIF_BI, 28, pw), fill=RED)
    note = ["Gray-box previs: where things stand, the lens, the", "camera's move and the timing. Not the film's look.",
            "Night to 0:44, dawn after. The song ends at 1:16."]
    x, y = m + pw + gap, head + (rows - 1) * rowh
    if len(SHOTS) % 2 == 1:
        for j, t in enumerate(note):
            d.text((x, y + 40 + j * 40), t, font=font(SANS, 27), fill=(96, 90, 84))
    path = os.path.join(OUT, "storyboard_sheet.jpg")
    sheet.save(path, quality=90)
    print(path, sheet.size)


# ---------------------------------------------------------------- a check sheet from the finished films
def make_contact():
    for name in ("previs", "storyboard"):
        src = os.path.join(OUT, f"crownfall_{name}.mp4")
        tw, th = 640, 360
        sheet = Image.new("RGB", (tw * 3, th * len(SHOTS)), (0, 0, 0))
        for r, s in enumerate(SHOTS):
            for c, t in enumerate((s["start"] + 0.25, s["start"] + s["dur"] / 2, s["start"] + s["dur"] - 0.25)):
                raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-vf", f"scale={tw}:{th}",
                                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
                sheet.paste(Image.frombytes("RGB", (tw, th), raw), (c * tw, r * th))
        path = os.path.join(OUT, f"check_final_{name}.jpg")
        sheet.save(path, quality=86)
        print(path, sheet.size)


def main():
    todo = sys.argv[1:] or ["previs", "storyboard", "sheet", "contact"]
    os.makedirs(OUT, exist_ok=True)
    for what in todo:
        {"previs": make_previs, "storyboard": make_storyboard, "sheet": make_sheet, "contact": make_contact}[what]()


if __name__ == "__main__":
    main()
