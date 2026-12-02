"""Take 4's free fixes (the author's CapCut take, 2 December 2026): four picture fixes and the silence.

1. The opening wide (frames 0-80): the figure at Stan's corner (Stan) throws his arms up and kicks back cheering; the
   prompt has the floor erupt while Stan stays unmoved. His typing drawing (frame 0) is held over everything he does,
   inside his zone only (where the frame differs from frame 0); the cheering clerks behind stay as drawn.
2. Piper's cut (frames 191-250): her desk carries Stan's brass STAN / MANAGER nameplate. Removed: the desk under it
   filled by a smooth (harmonic) fill from the plate's border, and the keyboard's hidden lower part rebuilt by copying
   its visible cross-section along its slope (key pitch repeats). The layout is held, so one clean patch serves every
   frame; Piper never crosses it.
3. Piper's cut: a green-skinned clerk in a white shirt cheering behind her reads as Stan; his skin is recoloured to the
   pale clerk tone of the two beside him (hue and saturation only, the drawing's shading kept).
4. The clock (frames 661-720): the model's second hand drifts at about 35 s. Redrawn: the red hand painted out of a clean
   plate and drawn again at 3 s, stepping to 4 s and 5 s exactly on the take's own ticks (27.87 and 28.89 s); its third
   tick (29.99 s) lands on the cut.
5. The silence (20.4-30.04 s, after Stan's line): the take's faint hiss bed (about -51 dB) taken 20 dB lower, the clock's
   ticks kept, so the first true quiet in the film is quiet.

Usage: fix_k04.py IN.mp4 OUT.mp4 [--pix-fmt yuv444p] [--check DIR]
"""
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np
import soundfile as sf

SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]
SR = 48000

# 1. the opening wide
WIDE = (0, 81)
STAN_ZONE = np.array([[100, 335], [470, 335], [470, 540], [600, 540], [600, 720], [0, 720], [0, 400], [100, 400]],
                     np.int32)  # his kick reaches x 600 at floor level
# 2. the nameplate
PLATE = (352, 612, 756, 716)           # x0, y0, x1, y1 around the nameplate and its shadow
PIPER = (191, 251)
KB_SRC = (260, 340)                    # the visible keyboard columns copied along it (edges: kb_top, kb_bottom)
KB_END = 642                           # the keyboard's right end
# 3. the green clerk
CLERK = (895, 0, 1165, 148)
# 4. the clock
CLOCK = (661, 721)
CENTRE, HAND_LEN, HAND_W = (643, 357), 200, 4.6   # measured on the model's hand (207 px to its tip, 4.7 wide)
TICKS = [(661, 3), (669, 4), (693, 5)]   # (first frame, seconds shown)


def harmonic_fill(img, mask, iters=600):
    out = img.astype(np.float32).copy()
    m = mask > 0
    out[m] = cv2.blur(img, (61, 61)).astype(np.float32)[m]
    for _ in range(iters):
        avg = cv2.blur(out, (3, 3))
        out[m] = avg[m]
    return out


def clean_nameplate(frame):
    """The desk under the plate filled row by row between the desk's own colour left and right of it; the keyboard's
    hidden lower part rebuilt between its top edge and its measured bottom edge (which slopes more steeply than the
    top), each column copied from the visible keyboard (key pitch repeating) at the same fraction of its height."""
    f = frame.astype(np.float32)
    mask = np.zeros(frame.shape[:2], np.uint8)
    cv2.fillPoly(mask, [np.array([[362, 617], [750, 625], [762, 720], [350, 720]], np.int32)], 255)
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))
    mask[int(kb_top(345)):int(kb_bottom(365)) + 1, 345:366] = 255  # the join, blended below
    out = f.copy()
    ys_m, xs_m = np.where(mask > 0)
    y_lo, y_hi = ys_m.min(), ys_m.max()
    xl, xr = xs_m.min() - 3, xs_m.max() + 3
    left_ok = lambda y: y > kb_bottom(xl) + 3
    rows = {}
    for y in range(y_lo, y_hi + 1):
        L = f[y, xl - 8:xl].mean(0) if left_ok(y) else None
        win = f[y, xr:xr + 24]
        hv = cv2.cvtColor(win.astype(np.uint8)[None], cv2.COLOR_BGR2HSV)[0]
        desk = hv[:, 2] > 150  # the desk's own colour there (not its dark edge lines)
        R = win[desk].mean(0) if y >= 614 and desk.sum() >= 4 else None
        rows[y] = (L, R)
    valid_L = [y for y, (L, R) in rows.items() if L is not None]
    valid_R = [y for y, (L, R) in rows.items() if R is not None]
    for y, (L, R) in rows.items():
        if L is None:
            L = rows[min(valid_L, key=lambda v: abs(v - y))][0]
        if R is None:
            R = rows[min(valid_R, key=lambda v: abs(v - y))][1]
        t = (np.arange(xl, xr + 1) - xl)[:, None] / float(xr - xl)
        out[y, xl:xr + 1] = L[None, :] * (1 - t) + R[None, :] * t
    span = KB_SRC[1] - KB_SRC[0]
    for x in range(xl, KB_END + 1):
        yt, yb = kb_top(x), kb_bottom(x)
        xs = KB_SRC[0] + ((x - KB_SRC[0]) % span)
        yts, ybs = kb_top(xs), kb_bottom(xs)
        for y in range(int(np.ceil(yt)), int(yb) + 1):
            if mask[y, x] == 0:
                continue
            fr = (y - yt) / (yb - yt)
            out[y, x] = f[int(round(yts + fr * (ybs - yts))), xs]
    # the join with the visible keyboard at the mask's left edge: a short horizontal blend, so no seam line shows
    for y in range(int(kb_top(349)), int(kb_bottom(363)) + 1):
        a, b = out[y, 347], out[y, 365]
        for x in range(348, 365):
            t = (x - 347) / 18.0
            out[y, x] = a * (1 - t) + b * t
    cv2.line(out, (KB_END, int(kb_top(KB_END))), (KB_END, int(kb_bottom(KB_END))), (40, 32, 44), 2, cv2.LINE_AA)
    soft = cv2.GaussianBlur(mask, (5, 5), 0).astype(np.float32)[:, :, None] / 255.0
    return f * (1 - soft) + out * soft


def kb_top(x):
    return 586 + 0.0875 * (x - 250)


def kb_bottom(x):
    # measured 646 at x=240 to 661 at x=350 (the near bevel); further right it runs parallel to the top edge
    return 646 + 0.136 * (x - 240) if x <= 350 else 661 + 0.095 * (x - 350)


def recolour_clerk(frame):
    x0, y0, x1, y1 = CLERK
    reg = frame[y0:y1, x0:x1]
    hsv = cv2.cvtColor(reg, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    green = ((h >= 15) & (h <= 38) & (s >= 45) & (v >= 45)).astype(np.uint8) * 255
    green = cv2.morphologyEx(green, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    a = cv2.GaussianBlur(green, (5, 5), 0).astype(np.float32)[:, :, None] / 255.0
    new = hsv.copy()
    new[:, :, 0] = 11
    new[:, :, 1] = s * 0.62
    new = cv2.cvtColor(np.clip(new, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    out = frame.astype(np.float32)
    out[y0:y1, x0:x1] = reg.astype(np.float32) * (1 - a) + new * a
    return out


def clock_plate(frame):
    """The model's second hand taken out as a band along its own line (found from its red pixels), so its pale
    anti-aliased edges go too; the face filled in (OpenCV inpainting)."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[:, :, 0].astype(int), hsv[:, :, 1].astype(int), hsv[:, :, 2].astype(int)
    red = ((h <= 6) | (h >= 172)) & (s >= 110) & (v >= 110)
    yy, xx = np.mgrid[0:frame.shape[0], 0:frame.shape[1]]
    r = np.hypot(xx - CENTRE[0], yy - CENTRE[1])
    hub = r <= 17
    sel = red & (r > 20) & (r < 230)
    ang = np.radians(np.median(np.degrees(np.arctan2(xx[sel] - CENTRE[0], -(yy[sel] - CENTRE[1]))) % 360))
    reach = r[sel].max() + 4
    band = np.zeros(frame.shape[:2], np.uint8)
    end = (int(CENTRE[0] + reach * np.sin(ang)), int(CENTRE[1] - reach * np.cos(ang)))
    tail = (int(CENTRE[0] - 26 * np.sin(ang)), int(CENTRE[1] + 26 * np.cos(ang)))
    cv2.line(band, tail, end, 255, 11)
    # and its soft trailing smear (up to 8 px to one side near the hub): every pixel in a wedge round the old angle
    # that is redder than the face's own pink (saturation about 70)
    a_deg = (np.degrees(np.arctan2(xx - CENTRE[0], -(yy - CENTRE[1]))) % 360)
    diff = np.abs((a_deg - np.degrees(ang) + 180) % 360 - 180)
    wedge = (diff <= 9) & (r > 15) & (r < reach + 6) & (s > 78)
    band[wedge] = 255
    band = cv2.dilate(band, np.ones((3, 3), np.uint8))
    band[hub] = 0
    band[(r > 175) & (v < 120)] = 0  # the dark tick marks near the rim stay as drawn (the hand never covers them)
    colour = np.median(frame[sel & (s >= 140)], 0)
    plate = cv2.inpaint(frame, band, 4, cv2.INPAINT_TELEA)
    return plate, hub, colour


def draw_hand(plate, original, hub, colour, seconds, scale=4):
    big = cv2.resize(plate, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    ang = np.radians(seconds * 6)
    cx, cy = CENTRE
    end = (cx + HAND_LEN * np.sin(ang), cy - HAND_LEN * np.cos(ang))
    tail = (cx - 22 * np.sin(ang), cy + 22 * np.cos(ang))
    p = lambda q: (int(round(q[0] * scale)), int(round(q[1] * scale)))
    cv2.line(big, p(tail), p(end), tuple(int(c) for c in colour), int(round(HAND_W * scale)), cv2.LINE_AA)
    out = cv2.resize(big, (plate.shape[1], plate.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32)
    out[hub] = original[hub]  # the hub drawn over the hand, as on the model's clock
    return out


def fix_audio(inp, tmp):
    wav = os.path.join(tmp, "a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-vn", "-ac", "2", "-ar", str(SR), wav], check=True)
    a, _ = sf.read(wav, always_2d=True)
    m = np.abs(a.mean(1))
    gain = np.ones(len(a))
    s0 = int(20.4 * SR)
    ramp = int(0.25 * SR)
    gain[s0:] = 10 ** (-20 / 20)
    gain[s0:s0 + ramp] = np.linspace(1, 10 ** (-20 / 20), ramp)
    env = np.array([m[i:i + 240].max() for i in range(0, len(m), 240)])
    for k, e in enumerate(env):  # the clock's ticks kept at full level, with short ramps round them
        t = k * 240
        if t > s0 + ramp and 20 * np.log10(e + 1e-9) > -34:
            a0, a1 = max(s0, t - int(0.03 * SR)), min(len(a), t + int(0.12 * SR))
            win = np.ones(a1 - a0)
            r = int(0.01 * SR)
            win[:r] = np.linspace(10 ** (-20 / 20), 1, r)
            win[-r:] = np.linspace(1, 10 ** (-20 / 20), r)
            gain[a0:a1] = np.maximum(gain[a0:a1], win)
    out = os.path.join(tmp, "fixed.wav")
    sf.write(out, a * gain[:, None], SR)
    return out


def main():
    inp, outp = sys.argv[1], sys.argv[2]
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    tmp = tempfile.mkdtemp()
    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    h, w = frames[0].shape[:2]
    zone = np.zeros((h, w), np.uint8)
    cv2.fillPoly(zone, [STAN_ZONE], 255)
    stan = frames[WIDE[0]].astype(np.int16)
    plate_patch = clean_nameplate(frames[PIPER[0]])
    pm = np.zeros((h, w), np.uint8)
    x0, y0, x1, y1 = PLATE
    pm[y0 - 6:y1, x0 - 6:x1 + 4] = 255
    pa = cv2.GaussianBlur(pm, (9, 9), 0).astype(np.float32)[:, :, None] / 255.0
    cplate, hub, hand_colour = clock_plate(frames[CLOCK[0] + 30])
    wav = fix_audio(inp, tmp)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", pix, "-c:a", "aac", "-b:a", "256k",
                            outp], stdin=subprocess.PIPE)
    checks = {}
    for i, f in enumerate(frames):
        g = f.astype(np.float32)
        if WIDE[0] <= i < WIDE[1]:
            moved = (np.abs(f.astype(np.int16) - stan).max(2) > 22).astype(np.uint8) * 255
            moved = cv2.bitwise_and(cv2.dilate(moved, np.ones((9, 9), np.uint8)), zone)
            a = cv2.GaussianBlur(moved, (7, 7), 0).astype(np.float32)[:, :, None] / 255.0
            g = g * (1 - a) + stan.astype(np.float32) * a
        if PIPER[0] <= i < PIPER[1]:
            g = g * (1 - pa) + plate_patch * pa
            g = recolour_clerk(np.clip(g, 0, 255).astype(np.uint8))
        if CLOCK[0] <= i < CLOCK[1]:
            secs = [s for f0, s in TICKS if i >= f0][-1]
            g = draw_hand(cplate, f.astype(np.float32), hub, hand_colour, secs)
        g = np.clip(g, 0, 255).astype(np.uint8)
        if check and i in (40, 60, 220, 665, 680, 700):
            checks[i] = (f, g)
        enc.stdin.write(g.tobytes())
    enc.stdin.close()
    enc.wait()
    if check:
        for i, (f, g) in checks.items():
            cv2.imwrite(f"{check}/fix_{i}.jpg", np.hstack([f, g]))
    print("fixed", len(frames), "frames")


if __name__ == "__main__":
    main()
