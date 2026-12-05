#!/usr/bin/env python3
"""TWELVE: the Prisoners / Get Out night look, and a slow creeping push-in, on a take. Free, made here.

    python tools/look_grade.py <in.mp4> <out.mp4> [--push t0,t1,scale,cx,cy] [--hold_until t2,cx2,cy2]
                               [--from S --to S] [--strength 1.0] [--preset corridor|press|street|house]
                               [--festive K]

The look (design/BIBLE.md, "The look", point 5): muted and desaturated, colour only where a real lamp puts it; night
nearly black and read by its lights; one source at a time. Per frame:
  1. colour: keep about half the saturation, a little more in warm lights (lamps, windows, candles);
  2. the blue night pulled toward cold grey where it is blue and not bright;
  3. mids and shadows brought down on a curve while the lights keep their level, so the dark between lamps goes
     nearly black and a face keeps only the side its source reaches;
  4. a soft shoulder on anything near white (blown TV lamps, lit snow);
  5. a gentle darkening toward the frame's edges.
The push-in (Get Out's creeping camera on a man on the phone): from t0 to t1 the frame scales from 1 to `scale`
about a centre that moves from the frame's centre to (cx, cy) (fractions of the width and height), eased; after t1 it
holds, and with --hold_until the centre drifts to (cx2, cy2) by t2. Lanczos, on the original pixels. Times are the
take's own seconds. The take's sound is copied unchanged. --strength scales the grade (0 = none, 1 = as above).

Without --preset the grade is exactly the one above (approved on take 3). The presets are tuned on measurements, 1 Dec,
of 48 Prisoners stills from stillslab.com and of the night street in the author's Get Out breakdown
(out/inspiration/getout_breakdown.mp4: filmed off a TV, so its blacks are lifted by the room; only its colours and the
lamp-to-street ratio are used). Levels are 8-bit luma codes (0-255); colour is CIE Lab a* (- green, + magenta) and
b* (- blue, + yellow). What the references measured:
  Prisoners night exteriors (4 stills): black 2-3 (never 0), middle 8, 74% of the frame below code 15, brightest
    1% at 114-180 and almost nothing near white; shadows colourless (chroma 2, b* +1); lamps warm (b* +15 to +23).
  Prisoners vigil: middle 9, candles warm (light b* +28, chroma 30), mid-tones warm (b* +25) from the candles alone.
  Prisoners house at night (the lit porch, the lit window): middle 10, window light b* +23 against colourless dark.
  Prisoners dark interiors (14): black 3-4, middle 24, warm mids b* +18; institutional rooms and the hospital
    corridor (5): black 5-9, middle 78, top 5% at 156 (tired, not blazing), low colour (mid chroma 11), cream not
    green (a* +3, b* +10).
  Get Out street: lamp pools sodium gold (light chroma 33, b* +31), shadows faintly cool (b* -5), the street only
    about 13 codes above its black, lamps 8x the rest.
  Our takes before any grade: everything blue (shadows b* -4 to -11), green-teal corridor (light a* -12), blacks at 0,
    snow glowing over the whole street (middle 38). The default grade: blacks still 0, the vigil crushed to a middle
    of 2 (faces lost), lamp and candle colour flattened to grey (light b* 7-8).
Presets (measured on frames of takes 1-3, numbers are after the preset; compare with the references above):
  corridor  the station corridor and evidence room. Strip lights made tired and cream instead of green-teal (light
            a* -12 -> -1), the top rolled off (top 1% 250 -> 197), black floor 5, middle 60, the red boxes keep
            their colour (mid chroma 26) as the one colour in the room, the blue-white glass door made near-grey.
  press     the press conference in snow and the vigil. Candles and TV lamps the only sources: the blue night made
            slate (shadow b* -10 -> 0), candles and the tree pushed warm (b* 16), TV lamps rolled off (top 1% 239 ->
            199), black floor 3, and the low tones kept instead of crushed (vigil middle 7, Prisoners 9; default 2).
  street    Get Out's pavement: pools of gold at lamps and windows, darkness between. Snow away from a warm light
            pulled down so it does not glow (middle 38 -> 10, 64% below code 15; Prisoners 8 and 74%), lamps and
            windows kept bright and gold (b* 26, chroma 27; Get Out 31/33), 8-10x brighter than the rest; cool-
            neutral shadows (b* -1), black floor 2.
  house     the gate, garden and lit house: as street but the window keeps more of its level and warmth (welcoming
            against the cold garden; never rolled off before 0.76) while the garden goes as dark as the street.
--festive K (default 0 = off, every existing call unchanged). The author, 1 Dec: "Use Prisoners as your base grade,
  but preserve slightly more saturation in the Christmas reds and golden lights." After the preset grade, in Lab:
  pixels that were Christmas red in the take (hue 35 deg +-25, chroma over 28, not dark: L over 18, so dark coats and
  skin are left alone) and golden lights (hue 76 deg +-22, chroma over 22, bright: L over 45, so lit faces barely
  count) keep K more chroma (chroma x (1 + K)); reds are held to their own hue (the preset's gold push must not turn
  a red box orange) and golds are held between 62 and 82 deg (never yellow-green). Plus, for the Eterna-RDI 4511
  film-out of Prisoners: a soft print shoulder (nothing clips: white tops out at code 251) and fine, mid-weighted
  monochrome grain (about 1.3 codes; it also dithers the dark gradients against banding). The final grade is K 0.30.
"""
import subprocess, sys, tempfile
import cv2
import numpy as np


def opt(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def grade(bgr, k=1.0, preset=None, festive=0.0, seed=0):
    if preset:
        return grade_preset(bgr, PRESETS[preset], k, festive, seed)
    x = bgr.astype(np.float32) / 255.0
    y = (0.0722 * x[..., 0] + 0.7152 * x[..., 1] + 0.2126 * x[..., 2])[..., None]
    warm = np.clip((x[..., 2] - x[..., 0]) * 4, 0, 1)[..., None]
    s = 1 - k * (1 - (0.50 + 0.25 * warm))
    x = y + (x - y) * s
    blue = np.clip((x[..., 0] - x[..., 2]) * 3, 0, 1) * (1 - np.clip(y[..., 0] * 1.6, 0, 1))
    x[..., 0] -= 0.06 * k * blue; x[..., 1] -= 0.01 * k * blue
    y2 = 0.0722 * x[..., 0] + 0.7152 * x[..., 1] + 0.2126 * x[..., 2]
    t = np.clip(y2, 1e-4, 1)
    curve = np.where(t < 0.75, (t / 0.75) ** 1.45 * 0.75 * 0.92, 0.69 + (t - 0.75) * 1.24)
    curve = t + k * (curve - t)
    x *= (curve / t)[..., None]
    sh = 0.85 + (1 - np.exp(-(x - 0.85) * 4)) * 0.15 / (1 - np.exp(-0.6))
    x = np.where(x > 0.85, x + k * (sh - x), x)
    H, W = x.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    x *= (1 - k * 0.22 * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]
    return np.clip(x * 255 + 0.5, 0, 255).astype(np.uint8)


# Presets (see the docstring for what each is for and the measured numbers behind it). Keys:
#   sat / sat_warm   saturation kept everywhere / extra kept where the colour is warm (lamps, candles, windows)
#   warm_gold        b* (yellow) added to warm lights, pushing lamp and candle light toward gold
#   neutral_blue / neutral_green   share of blue / green-teal cast taken out (toward grey)
#   knee, mid, gamma tone curve: below `knee` out = knee*mid*(t/knee)**gamma, above it a straight line to 1
#   snow             darkening of bright, cold, unlit surfaces (snow, sky) so only lamp-lit snow glows
#   pool, pool_r     darkening of whatever is far from a warm light (pools of light, darkness between), radius
#   warm_keep        share of a warm light's own level it keeps through the curve (the window stays bright)
#   shoulder, ceil   roll-off start and the level pure white is brought to
#   floor            black floor in 8-bit codes (Prisoners: deep but never empty)
#   sh_b             b* tint in the shadows (+ warm, - cool);  vig: edge darkening
PRESETS = {
    'corridor': dict(sat=0.70, sat_warm=0.30, warm_gold=3.0, neutral_blue=0.65, neutral_green=0.75, knee=0.70, mid=0.92,
                     gamma=1.18, snow=0.0, pool=0.0, pool_r=0.0, warm_keep=0.0, shoulder=0.62, ceil=0.78, floor=5.0,
                     sh_b=1.0, vig=0.18, blue_a=0.65),
    'press': dict(sat=0.52, sat_warm=1.00, warm_gold=16.0, neutral_blue=0.85, neutral_green=0.4, knee=0.70, mid=0.90,
                  gamma=1.20, snow=0.35, pool=0.0, pool_r=0.0, warm_keep=0.5, shoulder=0.68, ceil=0.86, floor=2.5,
                  sh_b=1.0, vig=0.24, skin_guard=1.0, blue_a=0.85),
    'street': dict(sat=0.50, sat_warm=0.45, warm_gold=6.0, neutral_blue=0.75, neutral_green=0.4, knee=0.75, mid=0.85,
                   gamma=1.55, snow=0.55, pool=0.55, pool_r=0.07, warm_keep=0.6, shoulder=0.70, ceil=0.82, floor=2.0,
                   sh_b=-1.5, vig=0.25),
    'house': dict(sat=0.50, sat_warm=0.65, warm_gold=9.0, neutral_blue=0.80, neutral_green=0.4, knee=0.75, mid=0.85,
                  gamma=1.55, snow=0.60, pool=0.55, pool_r=0.07, warm_keep=0.85, shoulder=0.76, ceil=0.90, floor=2.0,
                  sh_b=-1.0, vig=0.22),
}


_VIG = {}


def festive_weight(L, a, b):
    """0..1: how much a pixel of the ungraded take is a Christmas red or a golden light (see the docstring)."""
    C = np.sqrt(a * a + b * b)
    h = np.degrees(np.arctan2(b, a))
    red = np.clip((25 - np.abs(h - 35)) / 12, 0, 1) * np.clip((C - 28) / 18, 0, 1) * np.clip((L - 18) / 14, 0, 1)
    gold = np.clip((22 - np.abs(h - 76)) / 10, 0, 1) * np.clip((C - 22) / 18, 0, 1) * np.clip((L - 45) / 20, 0, 1)
    return red, gold, h


def festive_pass(x, red, gold, h0, K, seed):
    lab = cv2.cvtColor(x, cv2.COLOR_BGR2LAB)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.sqrt(a * a + b * b)
    h = np.degrees(np.arctan2(b, a))
    m = np.maximum(red, gold)
    C2 = C * (1 + K * m)
    hr = h + red * (h0 - h)                                  # reds back to their own hue (no orange drift)
    hg = np.clip(h, 62, 82)                                   # golds kept gold, never yellow-green
    h2 = np.where(red >= gold, hr, h + gold * (hg - h))
    r = np.radians(h2)
    x = cv2.cvtColor(np.dstack([L, C2 * np.cos(r), C2 * np.sin(r)]).astype(np.float32), cv2.COLOR_LAB2BGR)
    # Eterna-RDI print shoulder: from 0.90 roll smoothly to 0.985 (code 251), no channel clips
    sh = 0.90 + (1 - np.exp(-(x - 0.90) / 0.085)) * 0.085
    x = np.where(x > 0.90, sh, x)
    # fine monochrome grain, strongest in the mids, gentle in deep black and near white
    y = 0.0722 * x[..., 0] + 0.7152 * x[..., 1] + 0.2126 * x[..., 2]
    amp = (0.6 + 0.9 * np.clip(np.sin(np.clip(y, 0, 1) * np.pi) * 1.4, 0, 1)) / 255.0
    g = np.random.default_rng(seed).standard_normal(y.shape, dtype=np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 0.6) * 1.55
    amp = amp.astype(np.float32)
    return x + (amp * g)[..., None]


def grade_preset(bgr, P, k=1.0, festive=0.0, seed=0):
    x = bgr.astype(np.float32) / 255.0
    H, W = x.shape[:2]
    lab = cv2.cvtColor(x, cv2.COLOR_BGR2LAB)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    if festive:
        f_red, f_gold, f_h = festive_weight(L, a, b)
    t0 = 0.0722 * x[..., 0] + 0.7152 * x[..., 1] + 0.2126 * x[..., 2]
    warm = np.clip((b - 4) / 16, 0, 1) * np.clip((x[..., 2] - x[..., 0]) * 5, 0, 1)
    if P.get('skin_guard'):
        # skin is warm but soft (low chroma, not a light): without this it took the warm saturation and gold push in
        # blotches (rust-orange patches on the faces in the press takes). Only strong colour (red boxes, ribbons,
        # tree) or bright lights (candles, lamps, windows) count as warm.
        C0 = np.sqrt(a * a + b * b)
        h0 = np.degrees(np.arctan2(b, a))
        keep = np.maximum(np.maximum(np.clip((C0 - 22) / 12, 0, 1), np.clip((L - 70) / 12, 0, 1)), np.clip((h0 - 52) / 10, 0, 1))
        warm = warm * (1 - P['skin_guard'] * (1 - keep))
    cold = np.clip(-b / 12, 0, 1)
    green = np.clip(-a / 8, 0, 1)
    s = P['sat'] + P['sat_warm'] * warm
    s = 1 + k * (s - 1)
    a2 = a * s * (1 - k * P['neutral_green'] * green)
    if P.get('blue_a'):
        # a saturated blue carries +a* (violet); taking out only its b* left it magenta / maroon (blue wrapping paper,
        # blue window): take the +a* of cold pixels down with it, so blue goes to slate grey
        a2 = np.where(a2 > 0, a2 * (1 - k * P['blue_a'] * cold), a2)
    b2 = b * s * (1 - k * P['neutral_blue'] * cold) + k * P['warm_gold'] * warm * np.clip((t0 - 0.15) * 3, 0, 1)
    x = cv2.cvtColor(np.dstack([L, a2, b2]).astype(np.float32), cv2.COLOR_LAB2BGR)
    t = np.clip(0.0722 * x[..., 0] + 0.7152 * x[..., 1] + 0.2126 * x[..., 2], 1e-4, 1)
    kn, m, g = P['knee'], P['mid'], P['gamma']
    v = kn * m
    c = np.where(t < kn, (t / kn) ** g * v, v + (t - kn) * (1 - v) / (1 - kn))
    c = c + P['warm_keep'] * warm * np.clip((t - 0.25) * 4, 0, 1) * (t - c)
    if P['snow']:
        c *= 1 - P['snow'] * cold * (1 - warm) * np.clip((t - 0.25) / 0.45, 0, 1)
    if P['pool']:
        r = max(3, int(P['pool_r'] * W)) | 1
        lit = cv2.GaussianBlur(warm * t0, (0, 0), r / 2.0)
        near = np.clip(lit / 0.05, 0, 1) ** 0.6
        c *= 1 - P['pool'] * (1 - near) * (1 - warm)
    c = t + k * (c - t)
    x *= (c / t)[..., None]
    sh0, ce = P['shoulder'], P['ceil']
    rr = 1.0 / max(ce - sh0, 1e-3)
    shc = sh0 + (1 - np.exp(-(x - sh0) * rr)) * (ce - sh0) / (1 - np.exp(-(1 - sh0) * rr))
    x = np.where(x > sh0, x + k * (shc - x), x)
    if P['sh_b']:
        y = 0.0722 * x[..., 0] + 0.7152 * x[..., 1] + 0.2126 * x[..., 2]
        w = k * np.clip(1 - y / 0.15, 0, 1) * P['sh_b'] / 255.0 * 2.0
        x[..., 2] += w; x[..., 0] -= w
    if (H, W) not in _VIG:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        _VIG[(H, W)] = np.clip(np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) - 0.55, 0, 1) ** 1.5
    x *= (1 - k * P['vig'] * _VIG[(H, W)])[..., None]
    if festive:
        x = festive_pass(np.clip(x, 0, 1).astype(np.float32), f_red, f_gold, f_h, festive, seed)
    fl = k * P['floor'] / 255.0
    x = fl + np.clip(x, 0, 1) * (1 - fl)
    return np.clip(x * 255 + 0.5, 0, 255).astype(np.uint8)


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    k = float(opt('--strength', 1.0))
    preset = opt('--preset')
    if preset and preset not in PRESETS: sys.exit('--preset must be one of: ' + ', '.join(PRESETS))
    push = [float(v) for v in opt('--push').split(',')] if opt('--push') else None
    hold = [float(v) for v in opt('--hold_until').split(',')] if opt('--hold_until') else None
    t_from, t_to = float(opt('--from', 0)), float(opt('--to', 1e9))
    festive = float(opt('--festive', 0.0))
    cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS)
    W0, H0 = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    # frames go straight to the encoder as raw BGR (same pixels as the old PNG route, much faster on 2206-wide takes);
    # the sound is muxed afterwards from the take, cut to the graded range
    with tempfile.TemporaryDirectory() as td:
        vid = '%s/v.mp4' % td
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W0, H0),
                                '-framerate', '%g' % fps, '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow',
                                '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
        i = n = 0
        while True:
            ok, f = cap.read()
            if not ok: break
            t = i / fps; i += 1
            if t < t_from - 1e-6 or t > t_to + 1e-6: continue
            H, W = f.shape[:2]
            if push:
                t0, t1, sc, cx, cy = push
                u = ease((t - t0) / max(t1 - t0, 1e-6))
                s = 1 + (sc - 1) * u
                ccx, ccy = 0.5 + (cx - 0.5) * u, 0.5 + (cy - 0.5) * u
                if hold and t > t1:
                    t2, cx2, cy2 = hold
                    v = ease((t - t1) / max(t2 - t1, 1e-6))
                    ccx, ccy = cx + (cx2 - cx) * v, cy + (cy2 - cy) * v
                w, h = W / s, H / s
                x0 = min(max(ccx * W - w / 2, 0), W - w); y0 = min(max(ccy * H - h / 2, 0), H - h)
                M = np.array([[s, 0, -x0 * s], [0, s, -y0 * s]], np.float32)
                f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
            f = grade(f, k, preset, festive, seed=i)
            enc.stdin.write(np.ascontiguousarray(f).tobytes()); n += 1
        enc.stdin.close()
        if enc.wait(): sys.exit('encoder failed')
        cmd = ['ffmpeg', '-v', 'error', '-y', '-i', vid]
        cmd += ['-ss', '%.4f' % t_from, '-t', '%.4f' % (n / fps), '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', dst]
        subprocess.run(cmd, check=True)
    print('wrote %s: %d frames from %.2f s, grade %.2f (%s), festive %.2f, push %s' % (dst, n, t_from, k, preset or 'default', festive, push))


if __name__ == '__main__':
    main()
