"""THE D-WORD end credits (free, local): the title art card 4.0 s, then a 70.0 s smooth roll in the film's look.
Silent; the score is laid in at assembly. Usage: python make_end_credits.py <scratch_dir_with_stills> [--check]"""
import os, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1920, 1080, 24
TITLE_S, ROLL_S = 4.0, 70.0
OUT = os.path.join(ROOT, "out/credits/D-WORD_end_credits.mp4")
FR = os.path.join(ROOT, "out/credits/credits_frames")
F_HEAD = "/usr/share/fonts/opentype/inter/Inter-SemiBoldItalic.otf"       # the intro's small credit font
F_NAME = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBoldItalic.otf"  # the intro's big credit font
CREAM = np.array([0xF4, 0xE6, 0xCC], np.float32) / 255   # RGB, as the intro's cards
BRASS = np.array([0xCF, 0xA8, 0x5E], np.float32) / 255
SHADOW = np.array([0x1a, 0x06, 0x07], np.float32) / 255
SCR = sys.argv[1]

# --- the character stills: take, time, crop (x0, y0, x1, y1) in the 1920x1080 frame (4:3) ---
VIGN = {
    "stan":    ("K11_cel", 3.0, (150, 0, 1590, 1080)),
    "karen":   ("K01_cel", 16.5, (420, 150, 1500, 960)),
    "chazron": ("K01_cel", 12.0, (280, 0, 1720, 1080)),
    "piper":   ("K06_cel", 4.5, (0, 150, 840, 780)),
    "gary":    ("K07_cel", 16.5, (260, 60, 1580, 1050)),
}
VW, VH, VR, VB = 560, 420, 22, 3


def still(name):
    take, t, (x0, y0, x1, y1) = VIGN[name]
    p = os.path.join(SCR, f"v_{name}.png")
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", os.path.join(ROOT, "out/takes", take + ".mp4"),
                        "-frames:v", "1", p], check=True)
    im = cv2.imread(p)[y0:y1, x0:x1]
    return cv2.cvtColor(cv2.resize(im, (VW, VH), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32) / 255


def rounded_mask(w, h, r, ss=4):
    m = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], r * ss, fill=255)
    return np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255


def framed(img):
    """img (h,w,3 RGB 0-1) -> premultiplied RGBA with a thin brass border, rounded corners and a soft shadow."""
    h, w = img.shape[:2]
    pad = 40
    outer = rounded_mask(w + 2 * VB, h + 2 * VB, VR + VB)
    inner = rounded_mask(w, h, VR)
    Hh, Ww = h + 2 * VB + 2 * pad, w + 2 * VB + 2 * pad
    rgb = np.zeros((Hh, Ww, 3), np.float32)
    a = np.zeros((Hh, Ww), np.float32)
    sh = np.zeros((Hh, Ww), np.float32)
    sh[pad + 10:pad + 10 + outer.shape[0], pad + 6:pad + 6 + outer.shape[1]] = outer
    sh = cv2.GaussianBlur(sh, (0, 0), 12) * 0.75
    rgb += SHADOW * sh[..., None]; a += sh
    oy = ox = pad
    rgb[oy:oy + outer.shape[0], ox:ox + outer.shape[1]] = rgb[oy:oy + outer.shape[0], ox:ox + outer.shape[1]] * (1 - outer[..., None]) + BRASS * outer[..., None]
    a[oy:oy + outer.shape[0], ox:ox + outer.shape[1]] = a[oy:oy + outer.shape[0], ox:ox + outer.shape[1]] * (1 - outer) + outer
    iy, ix = oy + VB, ox + VB
    reg = rgb[iy:iy + h, ix:ix + w]
    rgb[iy:iy + h, ix:ix + w] = reg * (1 - inner[..., None]) + img * inner[..., None]
    return rgb, a


def background():
    rng = np.random.default_rng(9)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    centre = np.array([40, 16, 34], np.float32) / 255   # deep plum
    edge = np.array([9, 4, 9], np.float32) / 255        # near black
    k = np.clip((r - 0.15) / 1.05, 0, 1)[..., None]
    bg = centre * (1 - k) + edge * k
    n = cv2.resize(rng.standard_normal((H // 40, W // 40)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    bg *= (1 + 0.06 * n)[..., None]
    return np.clip(bg, 0, 1)


class Strip:
    def __init__(self, h):
        self.h = h
        self.rgb = np.zeros((h, W, 3), np.float32)
        self.a = np.zeros((h, W), np.float32)

    def over(self, y0, x0, rgb_pm, a):
        hh, ww = a.shape
        R, A = self.rgb[y0:y0 + hh, x0:x0 + ww], self.a[y0:y0 + hh, x0:x0 + ww]
        self.rgb[y0:y0 + hh, x0:x0 + ww] = rgb_pm + R * (1 - a[..., None])
        self.a[y0:y0 + hh, x0:x0 + ww] = a + A * (1 - a)

    def text(self, s, font, size, color, cy, tracking=0):
        f = ImageFont.truetype(font, size)
        l, t, r, b = f.getbbox(s)
        pad = 30
        w, h = r - l + 2 * pad + tracking * len(s), b - t + 2 * pad
        m = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(m)
        if tracking:
            x = pad - l
            for ch in s:
                d.text((x, pad - t), ch, font=f, fill=255)
                x += f.getlength(ch) + tracking
            w2 = int(x - tracking + pad + l)
        else:
            d.text((pad - l, pad - t), s, font=f, fill=255)
            w2 = w
        a = np.asarray(m, np.float32)[:, :w2] / 255
        x0 = (W - a.shape[1]) // 2
        y0 = int(round(cy - a.shape[0] / 2))
        sh = np.zeros_like(a)
        dy, dx = max(2, size // 22), max(2, size // 28)
        sh[dy:, dx:] = a[:-dy, :-dx]
        sh = cv2.GaussianBlur(sh, (0, 0), 1.2) * 0.8
        self.over(y0, x0, SHADOW * sh[..., None], sh)
        self.over(y0, x0, color * a[..., None], a)
        return a.shape[1]

    def rule(self, cy, x0, x1, th=2):
        a = np.zeros((th + 2, x1 - x0), np.float32)
        a[1:1 + th] = 1
        ramp = np.minimum(1, np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]) / 60.0)
        a *= ramp * 0.9
        self.over(int(cy) - 1, x0, BRASS * a[..., None], a)

    def image(self, rgb_pm, a, cy):
        x0 = (W - a.shape[1]) // 2
        self.over(int(round(cy - a.shape[0] / 2)), x0, rgb_pm, a)


def build():
    items, anchors = [], {}
    y = 0

    def credit(head, name, gap=300):
        nonlocal y
        items.append(("t", head, F_HEAD, 44, BRASS, y)); items.append(("t", name, F_NAME, 84, CREAM, y + 72))
        y += gap

    credit("Created by", "Osita Miles", 250)
    credit("Written and Directed by", "Osita Miles", 380)
    items.append(("h", "CHARACTERS", F_HEAD, 46, BRASS, y)); y += 230
    cast = [("STAN", "Employee of Eternity", "stan"), ("KAREN", "Supervisor, Damned Complaints", "karen"),
            ("CHAZ", None, "chazron"), ("RON", None, None), ("PIPER", None, "piper"), ("GARY", None, "gary"),
            ("THE ANNOUNCER", None, None)]
    for name, role, v in cast:
        items.append(("t", name, F_NAME, 84, CREAM, y))
        if role:
            items.append(("t", role, F_HEAD, 38, CREAM * 0.86, y + 70))
        if v:
            anchors[v] = y + (36 if role else 0)
        if name == "CHAZ":
            y += 170   # Chaz and Ron share a still
            continue
        if name == "RON":
            anchors["chazron"] = (anchors["chazron"] + y) / 2
        y += 440 if name != "THE ANNOUNCER" else 460
    credit("Produced by", "Osita Miles", 240)
    credit("Story", "Osita Miles", 240)
    credit("Editing, Sound and Music", "Osita Miles", 300)
    credit("Animation", "Osita Miles", 360)
    credit("In association with", "Fairground AI TV", 420)
    items.append(("t", "Made with free credits from @CapCut.", F_NAME, 56, CREAM, y))
    y += 330
    items.append(("t", "No souls were harmed in the making of this film.", F_HEAD, 46, CREAM * 0.92, y))
    items.append(("t", "Several were processed.", F_HEAD, 46, CREAM * 0.92, y + 70))
    y += 480
    art = cv2.cvtColor(cv2.imread(os.path.join(ROOT, "refs/X01_title-art.png")), cv2.COLOR_BGR2RGB)
    small = cv2.resize(art, (600, 338), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    fr = framed(small)
    art_cy = y
    items.append(("i", fr, art_cy))
    copy_cy = art_cy + fr[1].shape[0] / 2 - 40 + 60
    items.append(("t", "© 2026 Osita Miles", F_HEAD, 36, CREAM * 0.9, copy_cy))
    cines_cy = copy_cy + 110
    items.append(("t", "A Cines Production", F_NAME, 64, BRASS, cines_cy))
    end_centre = (art_cy - fr[1].shape[0] / 2 + 40 + cines_cy + 35) / 2
    top = 200
    st = Strip(int(cines_cy + 400 + top))
    for it in items:
        if it[0] == "t":
            st.text(it[1], it[2], it[3], it[4], it[5] + top)
        elif it[0] == "h":
            w = st.text(it[1], it[2], it[3], it[4], it[5] + top, tracking=10)
            st.rule(it[5] + top, W // 2 - w // 2 - 130, W // 2 - w // 2 - 20)
            st.rule(it[5] + top, W // 2 + w // 2 + 20, W // 2 + w // 2 + 130)
        else:
            st.image(it[1][0], it[1][1], it[2] + top)
    anchors = {k: v + top for k, v in anchors.items()}
    return st, anchors, end_centre + top, top


def offsets(n, s0, s1, t_move, t_dec):
    """screen top in strip coords per frame: constant speed, then a cosine ease to a stop, then a hold."""
    t = np.arange(n) / FPS
    v0 = (s1 - s0) / (t_dec + (t_move - t_dec) / 2)
    s = np.empty(n)
    for i, ti in enumerate(t):
        if ti <= t_dec:
            s[i] = s0 + v0 * ti
        elif ti <= t_move:
            u = ti - t_dec; D = t_move - t_dec
            s[i] = s0 + v0 * t_dec + v0 * (u / 2 + D / (2 * np.pi) * np.sin(np.pi * u / D))
        else:
            s[i] = s1
    return s, v0


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def main():
    check = "--check" in sys.argv
    st, anchors, end_centre, top = build()
    bg = background()
    vig = {k: framed(still(k)) for k in VIGN}
    side = {"stan": "L", "karen": "R", "chazron": "L", "piper": "R", "gary": "L"}
    nR = int(round(ROLL_S * FPS))
    first_y = top - 30                       # top of the first heading's box
    s0 = first_y - H - 8                     # the first line enters from the bottom at once
    s1 = end_centre - H / 2                  # the last block comes to rest centred
    s, v0 = offsets(nR, s0, s1, 63.0, 58.0)
    np.save(os.path.join(SCR, "offsets.npy"), s)
    d = np.diff(s)
    print(f"v0 {v0:.2f} px/s = {v0 / FPS:.3f} px/frame; steps const part min {d[:58*24].min():.4f} max {d[:58*24].max():.4f};"
          f" decel monotone {bool(np.all(np.diff(d[58*24-1:63*24]) <= 1e-9))}; strip h {st.h}")
    art = cv2.cvtColor(cv2.imread(os.path.join(ROOT, "refs/X01_title-art.png")), cv2.COLOR_BGR2RGB)
    art = cv2.resize(art, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255
    stp = np.dstack([st.rgb, st.a])

    def roll_frame(i):
        off = s[i]
        i0 = int(np.floor(off)) - 3
        a0, a1 = max(i0, 0), min(i0 + H + 8, st.h)
        sub = np.zeros((H + 8, W, 4), np.float32)
        if a1 > a0:
            sub[a0 - i0:a1 - i0] = stp[a0:a1]
        M = np.float32([[1, 0, 0], [0, 1, -(off - i0)]])
        sh = cv2.warpAffine(sub, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
        rgb, a = np.clip(sh[..., :3], 0, 1), np.clip(sh[..., 3], 0, 1)
        out = bg * (1 - a[..., None]) + rgb
        for k, (vr, va) in vig.items():
            yc = anchors[k] - off
            op = smooth((880 - yc) / 160) * smooth((yc - 200) / 160)
            if op <= 0:
                continue
            hh, ww = va.shape
            x0 = 0 if side[k] == "L" else W - ww
            y0 = H // 2 - hh // 2
            R = out[y0:y0 + hh, x0:x0 + ww]
            out[y0:y0 + hh, x0:x0 + ww] = vr * op + R * (1 - va[..., None] * op)
        tR = i / FPS
        if tR > ROLL_S - 1.25:                                  # the very end fades to black
            out *= 1 - smooth((tR - (ROLL_S - 1.25)) / 1.25)
        return out

    def title_frame(i):
        t = i / FPS
        k = smooth((t - (TITLE_S - 0.5)) / 0.5)
        return art * (1 - k) + roll_frame(0) * k if k > 0 else art

    def to8(x):
        return cv2.cvtColor((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR)

    if check:
        for name, fn in [("check_title.png", lambda: title_frame(48))] + \
                [(f"check_roll_{int(t)}s.png", (lambda t=t: roll_frame(int(t * FPS)))) for t in (6, 14, 22, 30, 40, 50, 66)]:
            cv2.imwrite(os.path.join(SCR, name), to8(fn()))
        return
    nT = int(round(TITLE_S * FPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-tune", "animation",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    keep = {48: "01_title_card.png", nT + int(26.5 * FPS): "02_roll_characters.png", nT + int(67 * FPS): "03_roll_end.png"}
    for i in range(nT + nR):
        f = to8(title_frame(i) if i < nT else roll_frame(i - nT))
        if i in keep:
            cv2.imwrite(os.path.join(FR, keep[i]), f)
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    print("frames", nT + nR, "title", nT, "roll", nR)


if __name__ == "__main__":
    main()
