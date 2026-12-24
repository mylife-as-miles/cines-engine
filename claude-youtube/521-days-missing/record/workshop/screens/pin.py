"""Stand-in plates for the screens group, and the corner-pin test through the real tools/composite.py and the film's grade.
    pin.py plates                      -> writes the stand-in plates (scratchpad) and out/gfx/screens/standin_speaker.jpg
    pin.py comp <dev> <tex.png> <out.jpg> [--gain g] [--amber amber_pass.png] [--grow px]
The pin path as the lead should run it (fixes P3 and P5 of the screens critique):
  * the texture is pinned GROW px (3) outside the screen's corners, so the partly covered pixels along the pin's
    anti-aliased edge sit on the dark bezel and not on the plate's white screen (the white leaking through them was the
    hot 2 px hairline round every pinned screen); the face's own light spills onto the bezel at sigma 6 px;
  * the amber is laid back AFTER the grade from the page's amber pass (PLAN.pass "amber", pinned the same way): its red
    channel is the mask m, and the frame becomes graded * (1 - m) + AMBER * m with AMBER = #FFB24A, plus the grade's
    grain inside m, so glows change only alpha, never hue, and the core reads at the token (saturation 0.71).
dev: phone | laptop | over | monitor. Plates are stand-ins (no stage frame exists yet): a dark ground, a device body, and
the screen as a flat white glow so the compositor's multiply shows the texture. Pins are plausible, not the stage's.
"""
import json, os, subprocess, sys
import numpy as np, cv2
ROOT = "/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0, ROOT + "/tools")
import composite as C  # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
AMBER = np.float32([255, 178, 74])
GRADE = ("curves=r='0/0.02 0.5/0.46 1/0.95':g='0/0.03 0.5/0.5 1/0.97':b='0/0.06 0.5/0.56 1/1',"
         "hue=s=0.55,format=rgb24,vignette=angle=PI/4.4,noise=alls=6:allf=u")


def rect(c, w, h, ang, persp=0.0):
    """corners TL, TR, BR, BL of a w x h rectangle centred on c, turned by ang degrees; persp narrows the top."""
    hw, hh = w / 2, h / 2
    pts = np.float32([[-hw * (1 - persp), -hh], [hw * (1 - persp), -hh], [hw, hh], [-hw, hh]])
    a = np.radians(ang); R = np.float32([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return (pts @ R.T + np.float32(c)).tolist()


PINS = {
    "phone": rect((960, 605), 300, 646, -28, 0.05),                          # the phone on the blanket, ~22 % wide
    "laptop": [[420, 170], [1480, 205], [1470, 850], [430, 880]],           # call_room.screen: the laptop close
    "over": [[1080, 360], [1530, 392], [1525, 690], [1085, 702]],           # call_room.over: the screen past a shoulder
    "monitor": [[520, 250], [1430, 232], [1440, 760], [515, 746]],          # gamer_room.screen: the monitor
    "phone_big": rect((960, 548), 420, 903, -7, 0.02),                      # a plate framed close: the face 420 px wide
}


def noise(seed, scale, shape=(H, W)):
    r = np.random.default_rng(seed).normal(0, 1, (shape[0] // scale + 2, shape[1] // scale + 2)).astype(np.float32)
    return cv2.resize(r, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)


def plate(dev):
    y = np.linspace(0, 1, H)[:, None]
    base = np.zeros((H, W, 3), np.float32)
    if dev.startswith("phone"):                                               # a dark wool blanket, folds, a weave
        g = 22 + 7 * noise(1, 240) + 3 * noise(2, 40) + 2.5 * np.sin(np.arange(W)[None, :] * 0.9) * np.sin(np.arange(H)[:, None] * 0.9)
        base[:] = np.stack([g * 0.92, g * 0.98, g * 1.1], -1)
    else:                                                                     # a dark room, a table edge low in frame
        g = 10 + 10 * np.exp(-((y - 0.45) ** 2) / 0.08) + 2 * noise(3, 200)
        base[:] = np.stack([g * 0.9, g, g * 1.15], -1)
        base[int(H * 0.86):] *= 1.6
    out = np.clip(base, 0, 255).astype(np.uint8)
    p = np.float32(PINS[dev])
    body = p + (p - p.mean(0)) * (0.07 if dev.startswith("phone") else 0.05)  # the bezel or body around the face
    cv2.fillConvexPoly(out, np.int32(body), (12, 13, 15), cv2.LINE_AA)
    if dev == "over":                                                         # a dark shoulder in the left foreground
        cv2.ellipse(out, (330, 1010), (520, 420), -12, 0, 360, (6, 7, 8), -1, cv2.LINE_AA)
    cv2.fillConvexPoly(out, np.int32(np.round(p * 16)), (236, 238, 242), cv2.LINE_AA, shift=4)
    return out                                                                # built in RGB order


def speaker_plate():
    """call_room.speaker stand-in: a dark table, a speakerphone body seen low, its grille, one small cold-white light."""
    y = np.linspace(0, 1, H)[:, None]
    g = 9 + 14 * np.exp(-((y - 0.62) ** 2) / 0.05) + 2 * noise(5, 160)
    img = np.clip(np.stack([g * 0.9, g, g * 1.15], -1), 0, 255).astype(np.uint8)
    cv2.ellipse(img, (960, 640), (430, 120), 0, 0, 360, (16, 18, 21), -1, cv2.LINE_AA)          # the body
    cv2.ellipse(img, (960, 618), (410, 104), 0, 0, 360, (24, 27, 31), -1, cv2.LINE_AA)          # its top face
    for yy in range(566, 650, 10):                                                               # the grille's holes
        for xx in range(770, 1100, 11):
            if ((xx - 930) / 165) ** 2 + ((yy - 604) / 50) ** 2 < 1:
                cv2.circle(img, (xx + (5 if (yy // 10) % 2 else 0), yy), 2, (9, 10, 12), -1, cv2.LINE_AA)
    cv2.circle(img, (1130, 640), 6, (26, 29, 34), -1, cv2.LINE_AA)                             # the lamp, unlit
    cv2.circle(img, (1130, 640), 6, (40, 44, 50), 1, cv2.LINE_AA)
    return img


def grade(rgb, out):
    tmp = out + ".raw.png"
    cv2.imwrite(tmp, cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-vf", GRADE, "-q:v", "3", out], check=True)
    os.remove(tmp)


def grow(pins, px):
    """the quad's corners moved px outward along each corner's bisector (exact for a rectangle, close for a pin)"""
    p = np.float64(pins); out = []
    for i in range(4):
        a, b, c = p[i - 1], p[i], p[(i + 1) % 4]
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        d = -(u + v); s = np.linalg.norm(d)
        sin_half = np.sqrt(max(1e-9, (1 - np.dot(u, v)) / 2))
        out.append(b + d / s * px / sin_half)
    return np.float32(out).tolist()


def comp(dev, tex, out, gain=1.4, amber=None, gpx=3.0):
    pl = plate(dev)
    pins = grow(PINS[dev], gpx)
    cm = C.Composite(pl, pins, "screen", tex=C.Texture(tex), tex_gain=gain, glow={"sigma_px": 6, "gain": 0.12})
    A = np.float64([[1, 0, 0], [0, 1, 0]])
    f = cm.frame(0, A)
    if amber is None:
        grade(f, out); return
    g_path = out + ".g.png"; grade(f, g_path)
    g = cv2.cvtColor(cv2.imread(g_path), cv2.COLOR_BGR2RGB).astype(np.float32); os.remove(g_path)
    # the amber pass warped straight onto the same (grown) pins, black outside: its red channel is the mask (warping it
    # through the plate multiply would leave a faint residue along the edge that the sRGB curve lifts into a hairline)
    am = cv2.cvtColor(cv2.imread(amber), cv2.COLOR_BGR2RGB).astype(np.float32)
    h, w = am.shape[:2]
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(pins))
    ma = cv2.warpPerspective(am, Hm, (W, H), flags=cv2.INTER_AREA if w > 900 else cv2.INTER_LINEAR, borderValue=(0, 0, 0))
    m = np.clip(ma[..., :1] / 255.0, 0, 1)
    grain = np.random.default_rng(7).normal(0, 2.2, g.shape[:2] + (1,)).astype(np.float32)
    o = g * (1 - m) + (AMBER[None, None] + grain) * m
    cv2.imwrite(out, cv2.cvtColor(np.clip(o, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR),
                [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "plates":
        cv2.imwrite(ROOT + "/out/gfx/screens/standin_speaker.jpg", cv2.cvtColor(speaker_plate(), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
        print("wrote standin_speaker.jpg")
    elif a[0] == "comp":
        gain = float(a[a.index("--gain") + 1]) if "--gain" in a else 1.4
        amb = a[a.index("--amber") + 1] if "--amber" in a else None
        gp = float(a[a.index("--grow") + 1]) if "--grow" in a else 3.0
        comp(a[1], a[2], a[3], gain, amb, gp); print("wrote", a[3])
