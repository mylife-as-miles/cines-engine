#!/usr/bin/env python3
"""Q14, the fleet comes down: moving sketches of its five shots, for the author's approval. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/animatic_q14.py
        ->  out/review/Q14_animatic.mp4 (25 s, 1280x720)

The five shots in the order of the film, each at its planned length. Every picture is a sketch made here from the
approved sheets (the ship of the line, the fleet's crew, the armies) laid on a painted dusk: it places things and shows
what moves and when. It is not how a take will look, and no sketch is ever attached to a take.

Shot names are in the band above the picture and what happens in the band below, never on the picture. The music is the
string theme, low, as a stand-in. tools/board_q14.py makes the storyboard sheet from the same sketches.
"""
import os, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))

FPS, CW, CH, PH = 24, 1280, 720, 544                                        # the canvas, and the picture's height on it (2.35:1)
TOP = (CH - PH) // 2
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
GOLD, PAPER, DIM = (214, 170, 96), (236, 236, 236), (130, 134, 142)
ell = lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
WARM, COLD = np.array([1.04, 0.76, 0.50], np.float32), np.array([0.56, 0.64, 0.75], np.float32)
SHOTS = [('SHOT 1 · THE FLEET COMES DOWN · symmetry', 6.0, 'From among the armies: the Weir centred on the horizon, and above it the fleet coming down out of the cloud, rank above rank.'),
         ('SHOT 2 · THE PORTS · leading lines (made: the Magi 2 take)', 5.0, 'One hull, its lines running to the stern. Its gunports open one after another, bow to stern.'),
         ('SHOT 3 · IN CLEAR · depth, over the shoulder', 5.0, 'Over an officer\'s dark shoulder: far off the flagship\'s lamp flashes, and a sailor chalks it down on a slate, a stroke for every flash. The lamp goes dark; the chalk stops.'),
         ('SHOT 4 · NEVER SEEN THE GROUND · a frame within a frame', 4.0, 'Inside the gun deck: two young gunners at an open port, a third pushing in; through it the ground far below and the fleet under them.'),
         ('SHOT 5 · THE ARMIES LOOK UP · silhouette', 5.0, 'From among the last rank: backs and spears black against the last of the day, and over them one huge hull. It comes lower; the heads tip back.')]


def cut(path, box, people=False, blank=None):
    """one thing cut from its grey sheet: (rgb, alpha), trimmed to what was found. blank: a rectangle inside the box
    that holds a label printed on the sheet; it is filled with the grey beside it first"""
    a = np.asarray(Image.open(P(path)).convert('RGB'))[box[1]:box[3], box[0]:box[2]].astype(np.float32)
    if blank:
        a[blank[1]:blank[3], blank[0]:blank[2]] = np.median(a[blank[1]:blank[3], blank[2]:blank[2] + 12].reshape(-1, 3), 0)
    L = a.mean(2)
    g = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    sd = np.sqrt(np.maximum(cv2.blur(g * g, (7, 7)) - cv2.blur(g, (7, 7)) ** 2, 0))
    if people:
        bg = np.median(np.concatenate([L[:, :6].ravel(), L[:, -6:].ravel()])); m = (np.abs(L - bg) > 20) | (sd > 5.5)
    else:
        m = (L > 158) | (sd > 5.5) | ((a[..., 2] - a[..., 0]) > 7)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, ell(15)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, ell(5))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8); m = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    ff = m.copy(); cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 1); m = m | (1 - ff)
    ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
    return a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1], cv2.GaussianBlur(m[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1].astype(np.float32), (0, 0), 1.0)


def dusk(rgb, alpha, haze=0.0, sky=(205, 140, 80)):
    """a white hull at dusk: warm on its belly, cold on its back; haze takes it toward the sky"""
    h = rgb.shape[0]; ys = np.where(alpha.sum(1) > 0)[0]; y = (np.arange(h, dtype=np.float32) - ys[0]) / max(1, ys[-1] - ys[0])
    w = np.clip((y - 0.62) / 0.30 + 0.5, 0, 1)[:, None, None]
    out = rgb * (COLD * (1 - w) + WARM * w) * 0.92
    return out * (1 - haze) + np.array(sky, np.float32) * haze


def paste(canvas, rgb, alpha, x, y, scale=1.0, opacity=1.0, mask=None):
    """lay (rgb, alpha) on the canvas with its top-left at (x, y); mask, if given, is a canvas-sized alpha multiplier"""
    if scale != 1.0:
        w, h = max(2, int(round(rgb.shape[1] * scale))), max(2, int(round(rgb.shape[0] * scale)))
        it = cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC
        rgb = cv2.resize(rgb, (w, h), interpolation=it); alpha = cv2.resize(alpha, (w, h), interpolation=it)
    x, y = int(round(x)), int(round(y)); H, W = canvas.shape[:2]; h, w = alpha.shape
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    a = alpha[y0 - y:y1 - y, x0 - x:x1 - x, None] * opacity
    if mask is not None:
        a = a * mask[y0:y1, x0:x1, None]
    canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1 - a) + rgb[y0 - y:y1 - y, x0 - x:x1 - x] * a


def noise(seed, shift=0.0, coarse=(7, 16), fine=(19, 44)):
    r = np.random.default_rng(seed); out = np.zeros((PH, CW + 200), np.float32)
    for k, (gh, gw) in enumerate((coarse, fine)):
        out += cv2.resize(r.standard_normal((gh, gw)).astype(np.float32), (CW + 200, PH), interpolation=cv2.INTER_CUBIC) * (1.0, 0.45)[k]
    s = int(shift) % 200; return out[:, s:s + CW]


def sky(u, horizon=0.88, seed=1, low=0.0):
    """the underside of the cloud at dusk: cold at the top of the frame, amber toward the horizon, a pale band on it"""
    y = np.linspace(0, 1, PH, dtype=np.float32) / horizon
    stops = [(0.0, (46, 52, 62)), (0.30, (104, 84, 70)), (0.60, (190, 122, 60)), (0.84, (226, 160, 88)), (0.96, (246, 206, 150)), (1.0, (252, 224, 176))]
    col = np.stack([np.interp(np.clip(y + low, 0, 1), [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)], 1).astype(np.float32)[:, None, :]
    img = np.repeat(col, CW, 1) * (1 + 0.16 * noise(seed, u * 26)[..., None])
    hy = int(PH * horizon)
    if hy < PH:
        img[hy:] = np.array([15, 14, 15], np.float32); img[hy:hy + 3] = np.array([70, 48, 30], np.float32)      # the plain: black basalt, the dusk along its edge
    return img


SHIP_SIDE = SHIP_HERO = CREW = ARMY = FLAG = None


def load():
    global SHIP_SIDE, SHIP_HERO, CREW, ARMY, FLAG
    FLAG = cut('refs/SHIP_V01_flagship.jpg', (40, 872, 1560, 1460), blank=(0, 0, 366, 84))        # the flagship, from its side, bow to the left
    SHIP_HERO = cut('refs/SHIP_V02_ship-of-the-line.jpg', (120, 20, 1320, 820)); SHIP_SIDE = cut('refs/SHIP_V02_ship-of-the-line.jpg', (640, 760, 2040, 1440))
    k = 3168 / 1400
    CREW = [cut('refs/CROWD_K05_fleet-crew.jpg', (int((c - 92) * k), 60, int((c + 92) * k), 1290), people=True) for c in (120, 305, 475, 632, 797, 962, 1130, 1297)]
    ARMY = [cut('refs/CROWD_K04_armies.jpg', (int((c - 62) * k), 30, int((c + 62) * k), 1300), people=True) for c in (88, 240, 372, 502, 612, 735, 852, 962, 1090, 1200, 1322)]


GROUND = None


def shot1(u):
    """the fleet comes down: symmetry. The film's own plain and Weir (the approved sheet, darkened to dusk), the Weir's
    arcade centred on the horizon, the armies black across the plain, and ranks of ships either side of the axis,
    coming down out of the cloud"""
    global GROUND
    if GROUND is None:
        g = np.asarray(Image.open(P('refs/crops/Q14_plain_weir.jpg')).convert('RGB').resize((CW, 290), Image.LANCZOS)).astype(np.float32)
        GROUND = g * np.array([0.34, 0.27, 0.22], np.float32)                 # the plain and the Weir, black against the last of the day
    hy = PH - 290 + 20                                                       # the Weir's top
    c = sky(u, horizon=2.0, seed=3, low=0.12)
    glow = np.exp(-((np.arange(PH, dtype=np.float32) - (hy - 6)) / 46.0) ** 2)[:, None, None] * 0.55                # the last of the day, along the horizon
    c = c * (1 - glow) + np.array([250, 214, 160], np.float32) * glow
    rgb, al = SHIP_SIDE; w0 = rgb.shape[1]; yy = np.arange(PH, dtype=np.float32)[:, None]
    for r, (sc, n, yb) in enumerate(((0.21, 2, 96), (0.150, 3, 150), (0.105, 4, 190), (0.075, 5, 220), (0.052, 6, 240))):
        prog = float(np.clip((u - 0.10 * r) / 0.70, 0, 1)); h = rgb.shape[0] * sc; span = CW * (0.86 - 0.05 * r)
        y = yb - h * (1.9 - 0.9 * prog)                                      # each rank comes down out of the cloud to its place
        veil = np.repeat(np.clip((yy - (yb - h * 2.0 + 10)) / (14 + 50 * sc), 0, 1), CW, 1)
        for k in range(n):
            x = CW / 2 + (k - (n - 1) / 2) * span / max(1, n - 0.3) - w0 * sc / 2
            paste(c, dusk(rgb, al, haze=0.50 - 1.4 * sc), al, x, y, sc, mask=veil)
    c[PH - 290 + 24:] = GROUND[24:]; blend = np.linspace(0, 1, 24, dtype=np.float32)[:, None, None]
    c[PH - 290:PH - 290 + 24] = c[PH - 290:PH - 290 + 24] * (1 - blend) + GROUND[:24] * blend
    r2 = np.random.default_rng(5)
    for row, (yb, hh) in enumerate(((hy + 34, 9), (hy + 46, 12), (hy + 62, 16))):                               # the armies, their backs to us: three ranks of spears
        for x in np.sort(r2.uniform(150, CW - 150, 120 - 20 * row)):
            cv2.line(c, (int(x), yb), (int(x + r2.uniform(-1, 1)), int(yb - hh * r2.uniform(1.4, 2.2))), (9, 8, 8), 1)
            cv2.circle(c, (int(x), yb - int(hh * 0.5)), max(1, hh // 5), (9, 8, 8), -1)
        cv2.rectangle(c, (150, yb - hh // 2), (CW - 150, yb + 2), (10, 9, 9), -1)
    return np.clip(c, 0, 255).astype(np.uint8)


def ports_of(rgb, al):
    """the open ports in the side view: the dark boxes in one row along the hull"""
    L = rgb.mean(2); h = L.shape[0]; band = np.zeros(L.shape, np.uint8); band[int(h * 0.70):int(h * 0.86)] = 1
    m = cv2.morphologyEx(((L < 92) & (band > 0) & (al > 0.9)).astype(np.uint8), cv2.MORPH_OPEN, ell(5))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    boxes = sorted(tuple(int(v) for v in st[i, :4]) for i in range(1, n) if 12 <= st[i, 2] <= 36 and 14 <= st[i, 3] <= 42)
    row = np.median([b[1] for b in boxes]); return [b for b in boxes if abs(b[1] - row) < 10]


def shot2(u):
    """the ports: one hull long across the frame, ranks beyond; the lids open one after another, bow to stern
    (sketched from the sheet's side view: the take looks up at the hull from a little below)"""
    c = sky(u, horizon=0.93, seed=7, low=0.04)
    rs, als = SHIP_SIDE
    for sc, x, y, hz in ((0.12, 60, 40, 0.64), (0.12, 380, 74, 0.64), (0.12, 900, 30, 0.64), (0.19, 620, 150, 0.50), (0.19, 1030, 178, 0.50), (0.23, -70, 196, 0.42)):
        paste(c, dusk(rs, als, haze=hz), als, x, y + 10 * u, sc)
    rgb = rs.copy(); boxes = ports_of(rgb, als); t = u * 5.0; sc = 1.42
    shown = [b for b in boxes if b[0] * sc - 70 < CW]                         # the ports that are in the frame
    for i, (x, y, w, h) in enumerate(shown):
        if t < 0.75 + i * (2.6 / max(1, len(shown) - 1)) + 0.5:             # still shut: a lid flush with the planking (each takes about a second; the wave ends at about 4 s)
            hull = np.median(rgb[y + h + 5:y + h + 10, x:x + w].reshape(-1, 3), 0)
            cv2.rectangle(rgb, (x - 2, y - 3), (x + w + 2, y + h + 3), tuple(float(v) for v in hull), -1); cv2.rectangle(rgb, (x - 2, y - 3), (x + w + 2, y + h + 3), tuple(float(v * 0.80) for v in hull), 1)
    row = float(np.median([b[1] + b[3] / 2 for b in boxes]))
    paste(c, dusk(rgb, als), als, -70, PH * 0.50 - row * sc + 8 * u, sc)
    return np.clip(c, 0, 255).astype(np.uint8)


STROKES = ((0.4, 1.1, 1.7, 1), (2.0, 2.25, 2.6, 0), (2.9, 3.6, 4.2, 1))    # shot 3: the lamp lights, the lamp goes dark and the chalk starts, the stroke is done; long or short


def shot3(u):
    """in clear: depth, over the shoulder. We read over a sailor's shoulder with an officer. At the left edge the
    officer's shoulder and the back of his head, nearest, dark and soft; beyond him the sailor from behind, at the
    ship's side; on its flat top a slate, his left hand on its top edge, his chalk on it; far off at the right the
    flagship, small. Its lamp flashes at its bow, and for every flash the chalk makes a stroke: long for long, short for
    short. The lamp goes dark and stays dark; the chalk lifts. The lamp is not in the still or in the take: it is laid
    in afterwards, here, just before each stroke the take gives. (Shapes only: a take is made from its references and
    its prompt, never from this)"""
    t = u * 5.0
    g = np.linspace(0, 1, PH, dtype=np.float32)[:, None, None]
    c = np.array([52, 56, 64], np.float32) * (1 - g) + np.array([112, 110, 112], np.float32) * g + np.zeros((PH, CW, 3), np.float32)   # storm cloud, paler low down
    c *= (1 + 0.10 * noise(11, u * 26)[..., None])                              # the cloud, moving from left to right
    hz, rail = int(PH * 0.545), int(PH * 0.635)
    fall = np.linspace(1.0, 0.55, CW, dtype=np.float32)[None, :, None]         # the band is brightest at the left
    c[hz - 14:hz] = c[hz - 14:hz] * (1 - fall) + np.array([232, 196, 152], np.float32) * fall
    gh = np.linspace(0, 1, rail - hz, dtype=np.float32)[:, None, None]
    c[hz:rail] = np.array([58, 62, 70], np.float32) * (1 - gh) + np.array([30, 32, 37], np.float32) * gh   # under the band: a narrow strip of the plain far below, dark rock under haze
    c[hz + 14:hz + 24, 820:] = np.array([22, 23, 27], np.float32)               # the Weir, far off on it
    for xx in range(1010, 1130, 15):
        c[hz + 16:hz + 23, xx:xx + 8] = np.array([178, 158, 134], np.float32)  # its arches
    fr, fa = FLAG; sc = 190.0 / fr.shape[1]; fx, fy = 880, int(PH * 0.46 - fr.shape[0] * sc)
    paste(c, dusk(fr, fa, haze=0.45, sky=(120, 118, 120)), fa, fx, fy, sc)       # the flagship: far off and small, level, its bow to the left, its keel above the horizon
    lx, ly = int(fx + 0.105 * fr.shape[1] * sc), int(fy + 0.70 * fr.shape[0] * sc)
    if any(a <= t < b for a, b, _, _ in STROKES):                               # its lamp, at the bow: clipped to white (laid in afterwards)
        lamp = np.zeros((PH, CW), np.float32); cv2.circle(lamp, (lx, ly), 3, 1.0, -1)
        c += np.clip(cv2.GaussianBlur(lamp, (0, 0), 9) * 30 + cv2.GaussianBlur(lamp, (0, 0), 2) * 6, 0, 1)[..., None] * 255
    c[rail:] = np.array([84, 82, 84], np.float32)                               # our own ship: its side, chest high, across the frame: white timber in shade
    for yy in range(rail + 30, PH, 28):
        c[yy:yy + 2] = np.array([62, 60, 62], np.float32)
    c[rail:rail + 10] = np.array([178, 146, 110], np.float32) * fall + np.array([120, 110, 104], np.float32) * (1 - fall)   # its flat top, the dusk along it
    dark, rim, skin = (15, 15, 18), (150, 106, 62), (104, 72, 50)
    # the slate, standing on the ship's side, leaning back a little, its face toward us
    q = np.array([(650, 184), (800, 184), (808, rail + 4), (642, rail + 4)], np.int32)
    cv2.fillPoly(c, [q], (120, 112, 104), cv2.LINE_AA); cv2.fillPoly(c, [np.array([(659, 193), (791, 193), (798, rail - 5), (651, rail - 5)], np.int32)], (33, 35, 39), cv2.LINE_AA)
    chalk = (672.0, 302.0); x = 672.0
    for r, row in enumerate(((1, 0, 0, 1, 0), (0, 1, 1, 0))):                  # two rows written before the shot: long and short dashes, level
        xx = 672
        for long_ in row:
            ln = 20 if long_ else 8; cv2.line(c, (xx, 214 + r * 34), (xx + ln, 214 + r * 34), (214, 210, 200), 3, cv2.LINE_AA); xx += ln + 10
    for a, b, e, long_ in STROKES:                                              # the third row, written in the shot: each stroke after its flash
        ln = 20 if long_ else 8; done = float(np.clip((t - b) / (e - b), 0, 1))
        if done > 0:
            cv2.line(c, (int(x), 302), (int(x + ln * done), 302), (214, 210, 200), 3, cv2.LINE_AA)
        if t >= b:
            chalk = (x + ln * done, 302.0)
        if t >= e:
            chalk = (x + ln + 10, 302.0)
        x += ln + 10
    # the sailor: his back, his head in its soft cap, seen from behind and a little from his right
    cv2.fillPoly(c, [np.array([(296, PH), (318, 312), (396, 262), (548, 262), (636, 318), (672, PH)], np.int32)], dark, cv2.LINE_AA)
    cv2.rectangle(c, (436, 212), (508, 272), dark, -1); cv2.ellipse(c, (470, 158), (58, 74), 0, 0, 360, dark, -1, cv2.LINE_AA)
    cv2.ellipse(c, (470, 114), (72, 40), 0, 180, 360, (24, 24, 27), -1, cv2.LINE_AA); cv2.ellipse(c, (470, 114), (72, 14), 0, 0, 180, (24, 24, 27), -1, cv2.LINE_AA)   # the cap
    cv2.ellipse(c, (527, 168), (8, 15), 0, 0, 360, (58, 42, 32), -1, cv2.LINE_AA)                 # his right ear
    cv2.ellipse(c, (470, 114), (72, 40), 0, 180, 250, rim, 2, cv2.LINE_AA)                        # the dusk on the left of his cap
    for k in range(4):
        cv2.ellipse(c, (668 + k * 15, 186), (7, 11), 0, 0, 360, skin, -1, cv2.LINE_AA)            # the fingers of his left hand over the slate's top edge
    lift = 12 * float(np.clip((t - 4.3) / 0.4, 0, 1))                                              # the lamp stays dark: the chalk lifts
    hx, hy = chalk[0] + 12 + lift * 0.5, chalk[1] + 12 + lift
    cv2.fillPoly(c, [np.array([(600, 330), (640, 322), (700, 392), (664, 412)], np.int32)], (22, 22, 25), cv2.LINE_AA)       # his right upper arm, the elbow out to the right of his body
    cv2.fillPoly(c, [np.array([(664, 412), (700, 392), (hx + 20, hy + 20), (hx - 6, hy + 26)], np.int32)], (22, 22, 25), cv2.LINE_AA)   # his forearm
    cv2.ellipse(c, (int(hx + 6), int(hy + 10)), (19, 15), -30, 0, 360, skin, -1, cv2.LINE_AA)      # his right hand
    cv2.line(c, (int(chalk[0] + lift * 0.3), int(chalk[1] + lift * 0.8)), (int(hx), int(hy + 4)), (232, 228, 218), 4, cv2.LINE_AA)   # the chalk
    # the officer: nearest the lens, at the left edge: the back of his head, his coat's standing collar, his shoulder. Dark and soft
    lay = np.zeros((PH, CW, 3), np.float32); al = np.zeros((PH, CW), np.float32)
    for pts, col in ((np.array([(0, 318), (150, 318), (236, 372), (262, PH), (0, PH)], np.int32), (40, 40, 44)), (np.array([(0, 262), (132, 268), (150, 322), (0, 322)], np.int32), (58, 57, 60))):
        cv2.fillPoly(lay, [pts], col, cv2.LINE_AA); cv2.fillPoly(al, [pts], 1.0, cv2.LINE_AA)
    cv2.ellipse(lay, (44, 150), (104, 132), 0, 0, 360, (17, 17, 20), -1, cv2.LINE_AA); cv2.ellipse(al, (44, 150), (104, 132), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 5); al = cv2.GaussianBlur(al, (0, 0), 5)[..., None]
    c = c * (1 - al) + lay
    return np.clip(c, 0, 255).astype(np.uint8)


def shot4(u):
    """never seen the ground: a frame within a frame. From inside the gun deck, square to the ship's side, on the axis of
    one gunport: the port a square of dusk in a dark wall, the gun running out through it, a young gunner kneeling at
    each side of the barrel, dark against it. The one on the right leans in to look. Through the port: the horizon high,
    the plain far below, and ships of the lower ranks hanging under us. (Shapes only: a take is made from the approved
    references and its prompt, never from this)"""
    c = np.zeros((PH, CW, 3), np.float32) + np.array([13, 14, 16], np.float32)
    for xx in range(40, CW, 150):
        c[58:, xx:xx + 16] = np.array([23, 25, 29], np.float32)                 # the ship's ribs: white timber in the dark
    c[:52] = np.array([20, 21, 24], np.float32); c[52:58] = np.array([34, 34, 36], np.float32)  # a beam overhead
    for yy in range(470, PH, 26):
        c[yy:yy + 2] = np.array([30, 27, 24], np.float32)                       # the deck's planks
    x0, y0, x1, y1 = 459, 56, 821, 418; w, h = x1 - x0, y1 - y0          # two thirds of the frame's height, three tenths of its width
    g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    view = np.array([112, 113, 118], np.float32) * (1 - g) + np.array([46, 48, 54], np.float32) * g + np.zeros((h, w, 3), np.float32)   # the plain: pale with haze far off, darker under us
    view[:90] = np.array([74, 78, 86], np.float32); view[90:104] = np.array([228, 192, 150], np.float32)      # storm cloud in the top quarter, and under it the pale band on the horizon
    cv2.line(view, (0, 124), (w, 126), (34, 35, 39), 3, cv2.LINE_AA)            # the Weir, far off
    for xx in range(150, 230, 10):
        cv2.line(view, (xx, 124), (xx, 126), (176, 156, 132), 2)                # its arches
    for k, yy in enumerate((160, 178, 198)):
        cv2.line(view, (22 + 18 * k, yy), (w - 46 + 8 * k, yy + 3), (28, 28, 31), 2, cv2.LINE_AA)   # the armies: three thin dark lines
    rs, als = SHIP_SIDE
    for sc, sx, sy, hz in ((0.034, 44, 214, 0.34), (0.066, 60, 262, 0.20)):   # both left of the centre line; the nearer a quarter of the port's width
        paste(view, dusk(rs, als, haze=hz, sky=(100, 102, 108)), als, sx + 12 * u, sy + 10 * u, sc)   # ships of the lower ranks, under us, sinking
    c[y0:y1, x0:x1] = view
    c[y0 - 14:y0, x0 - 14:x1 + 14] = np.array([40, 40, 44], np.float32); c[y1:y1 + 14, x0 - 14:x1 + 14] = np.array([60, 54, 48], np.float32)   # the port's timber
    c[y0 - 14:y1 + 14, x0 - 14:x0] = np.array([36, 37, 41], np.float32); c[y0 - 14:y1 + 14, x1:x1 + 14] = np.array([156, 112, 68], np.float32)  # the dusk on its right-hand inner face
    iron, dark, rim = (19, 19, 22), (15, 16, 19), (150, 106, 62)
    cv2.fillPoly(c, [np.array([(640 - 22, y1 - 30), (640 + 22, y1 - 30), (640 + 70, PH), (640 - 70, PH)], np.int32)], iron, cv2.LINE_AA)   # the gun, seen from above and behind
    cv2.line(c, (640 - 24, y1 - 28), (640 - 70, PH - 4), rim, 2, cv2.LINE_AA)   # the dusk along its left flank
    cv2.rectangle(c, (640 - 118, PH - 60), (640 - 78, PH), (38, 32, 27), -1); cv2.rectangle(c, (640 + 78, PH - 60), (640 + 118, PH), (38, 32, 27), -1)   # its carriage

    def kneeler(hx, hy, lean, side):
        """a back and a head: flat, dark, the light of the port along the edge turned to it"""
        hx, hy = int(round(hx)), int(round(hy)); sh = hy + 44; t = np.array([(hx - 62, sh), (hx + 62, sh), (hx + 78 - 30 * lean * side, PH), (hx - 78 - 30 * lean * side, PH)], np.int32)
        cv2.fillPoly(c, [t], dark, cv2.LINE_AA); cv2.ellipse(c, (int(hx), int(hy)), (27, 34), 0, 0, 360, dark, -1, cv2.LINE_AA)
        cv2.ellipse(c, (int(hx), int(hy)), (27, 34), 0, 180 if side > 0 else 270, 270 if side > 0 else 360, rim, 2, cv2.LINE_AA)
        cv2.line(c, (int(hx - 62 * side), sh), (int(hx - 4 * side), sh - 6), rim, 2, cv2.LINE_AA)
    kneeler(522, 322, 0.6, 1)                                                   # the one at the left of the gun, a head lower, bent over the sill: already looking down
    e = float(np.clip((u - 0.12) / 0.6, 0, 1)); e = e * e * (3 - 2 * e)
    kneeler(818 - 64 * e, 178 + 34 * e, e, -1)                                  # the one at the right, his head on the horizon: leans in to look
    return np.clip(c, 0, 255).astype(np.uint8)


def shot5(u):
    """the armies look up: a silhouette. From among the last rank, low, looking over the shoulders of the rank in front
    and up: their helmets and spears black against the pale band on the horizon, the Weir a thin line between their
    shoulders, and over them more ship than sky. The hulls come lower; the heads tip back. (Shapes only: a take is made
    from its references and its prompt, never from this)"""
    g = np.linspace(0, 1, PH, dtype=np.float32)[:, None, None]
    c = np.array([54, 58, 66], np.float32) * (1 - g) + np.array([104, 106, 112], np.float32) * g + np.zeros((PH, CW, 3), np.float32)   # storm cloud, paler low down
    hz = int(PH * 0.79)
    c[hz - 16:hz] = np.array([230, 194, 152], np.float32)                      # the pale band on the horizon
    c[hz:hz + 10] = np.array([26, 27, 31], np.float32); c[hz + 10:] = np.array([16, 16, 19], np.float32)   # the Weir, and the plain under it
    for xx in range(250, 350, 13):
        c[hz + 2:hz + 8, xx:xx + 7] = np.array([190, 166, 138], np.float32)   # its arches, low on the left, off the centre line
    rs, als = SHIP_SIDE
    for sc, x, y, hzz in ((0.10, 70, 250, 0.55), (0.07, 300, 322, 0.62), (0.86, 380, -150, 0.12)):
        paste(c, dusk(rs, als, haze=hzz, sky=(96, 98, 104)), als, x, y + (70 * sc / 0.86) * u, sc)   # one huge hull, level, over the right; two small ships far off at the left
    dark, rim = (13, 13, 16), (150, 106, 62)
    tip = float(np.clip((u - 0.15) / 0.6, 0, 1)); tip = tip * tip * (3 - 2 * tip)
    for k, (hx, hy, w, helm) in enumerate(((150, 372, 1.55, 1), (430, 404, 1.25, 2), (760, 350, 1.75, 1), (1010, 410, 1.2, 0), (1210, 366, 1.6, 1))):
        hy = int(hy - 7 * tip); sh = hy + int(46 * w)
        t = np.array([(hx - int(74 * w), sh), (hx + int(74 * w), sh), (hx + int(92 * w), PH), (hx - int(92 * w), PH)], np.int32)
        cv2.fillPoly(c, [t], dark, cv2.LINE_AA); cv2.ellipse(c, (hx, hy), (int(30 * w), int(36 * w)), 0, 0, 360, dark, -1, cv2.LINE_AA)   # a back and a head
        if helm == 1:
            cv2.ellipse(c, (hx, hy - int(4 * w)), (int(40 * w), int(12 * w)), 0, 0, 360, dark, -1, cv2.LINE_AA)   # a helmet's brim
        if helm == 2:
            cv2.fillPoly(c, [np.array([(hx - int(34 * w), hy - int(20 * w)), (hx + int(34 * w), hy - int(20 * w)), (hx + int(50 * w), sh + 6), (hx - int(50 * w), sh + 6)], np.int32)], dark, cv2.LINE_AA)   # a hood
        cv2.ellipse(c, (hx, hy), (int(30 * w), int(36 * w)), 0, 150, 250, rim, 2, cv2.LINE_AA)       # the dusk on the left of each head
    for k, (sx_, lean) in enumerate(((290, -3), (575, 2), (905, -2), (1110, 3))):
        top = int(sx_ + lean + 6 * np.sin(u * 3.1 + k)); cv2.line(c, (sx_, PH), (top, 46), dark, 4, cv2.LINE_AA)   # spears of the rank ahead, swaying a hand's breadth
        cv2.fillPoly(c, [np.array([(top - 7, 50), (top, 6), (top + 7, 50)], np.int32)], dark, cv2.LINE_AA)        # their iron heads, in the frame
    return np.clip(c, 0, 255).astype(np.uint8)


MAKE = [shot1, shot2, shot3, shot4, shot5]


def main():
    load()
    T = lambda s: int(round(s * FPS)); total = sum(s[1] for s in SHOTS)
    f0, f2, f3 = ImageFont.truetype(BOLD, 19), ImageFont.truetype(REG, 22), ImageFont.truetype(REG, 17)
    vid = P('out/edits/_q14_animatic_v.mp4'); wav = P('out/edits/_q14_animatic.wav'); out = P('out/review/Q14_animatic.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{CW}x{CH}', '-r', str(FPS), '-i', '-', '-an',
                            '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    i = 0
    for (name, secs, what), make in zip(SHOTS, MAKE):
        n = T(secs)
        for k in range(n):
            t = i / FPS; pic = make(k / max(1, n - 1))
            c = Image.new('RGB', (CW, CH), (0, 0, 0)); c.paste(Image.fromarray(pic), (0, TOP)); d = ImageDraw.Draw(c)
            d.text((24, 18), 'Q14 · THE FLEET COMES DOWN · animatic (sketches from the design sheets)', fill=DIM, font=f3); d.text((24, 44), name, fill=GOLD, font=f0)
            clock = f'{int(t // 60)}:{t % 60:04.1f} / 0:{total:.0f}'; d.text((CW - 24 - d.textlength(clock, font=f3), 18), clock, fill=DIM, font=f3)
            rows, row = [], ''
            for wd in what.split():
                if d.textlength(row + wd, font=f2) > CW - 120:
                    rows.append(row.rstrip()); row = wd + ' '
                else:
                    row += wd + ' '
            rows.append(row.rstrip()); y0 = TOP + PH + (30 if len(rows) == 1 else 14)
            for r, txt in enumerate(rows):
                d.text(((CW - d.textlength(txt, font=f2)) / 2, y0 + r * 30), txt, fill=PAPER, font=f2)
            enc.stdin.write(np.asarray(c).tobytes()); i += 1
    enc.stdin.close(); assert enc.wait() == 0
    # the stand-in music: the string theme a semitone down, from where cut v31a leaves it, low
    from stretch import tape
    import soundfile as sf
    SR = 48000; raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', P('audio/score/THEME_demo1.mp3'), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    th = tape(np.frombuffer(raw, np.float32).reshape(-1, 2), -1.0); a0 = int(87.0 * SR); L = int(total * SR); m = th[a0:a0 + L] * 10 ** (-13 / 20)
    k = int(1.5 * SR); m[:k] *= np.linspace(0, 1, k)[:, None]; m[-k:] *= np.linspace(1, 0, k)[:, None]
    sf.write(wav, m, SR, subtype='PCM_16')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True)
    os.remove(vid); os.remove(wav)
    print('wrote', os.path.relpath(out, HERE), f'{total:.1f} s, {i} frames')


if __name__ == '__main__':
    main()
