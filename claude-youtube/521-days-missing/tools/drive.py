"""The night road runs: the car keeps its distance, so do we; what stands beside the road and the lane dashes come towards us.
For v2-07-07, run from the project folder:   python tools/drive.py OUT.mp4 FRAMES [frame,frame,... test.jpg]"""
import subprocess, sys
import cv2, numpy as np
D = "out/stages/desert_road/"; F = 50 / 36 * 1920; V = 14.0                  # focal length in px, metres per second
P = cv2.imread(D + "color_night_away.png").astype(np.float32); h, w = P.shape[:2]
wz = cv2.resize(np.load(D + "night_away.depth.npz")["w"].astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST); Z = 1 / np.maximum(wz, 1e-6)
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X0 = 960 - .0012 * F
r = np.arange(760, 1070); a, b = np.polyfit(r + .5, 1 / np.median(Z[760:1070, 1150:1250], axis=1), 1); YH = -b / a; FH = 1 / a      # the plane of the road: 1/Z = (y - YH) / FH
print("horizon %.1f height %.3f m vanishing x %.1f" % (YH, FH / F, X0))
plane = np.where(yy > YH + 1, FH / np.maximum(yy - YH, 1), 1e6); side = np.abs(xx - X0); s = np.clip((side - 105) / 120, 0, 1); s = s * s * (3 - 2 * s)   # what the car's lamps light stays
smooth = lambda m, q: cv2.GaussianBlur(m.astype(np.float32), (0, 0), q)
X_m = (xx + .5 - X0) * Z / F; isroad = (np.abs(X_m) <= 5.2) & (yy > YH + 4); ground = (Z < 1500) & (np.abs(X_m) > 5.2) & (yy > YH - 60)
veg = smooth(ground, .6) * (s > 0); post = (np.abs(xx - 659) < 9) & (yy > 630) & (yy < 712)
# the country beside the road has everywhere the same cross-section: how far to the side a ray meets it depends on its slope only
slope = (yy + .5 - YH) / np.maximum(side, 1); wall = np.full((h, w), 1e6, np.float32)
for here in (xx < X0, xx > X0):
    k = here & ground & (side > 150) & ~cv2.dilate(post.astype(np.uint8), np.ones((5, 5))).astype(bool); bins = np.arange(-.09, .14, .004); mid, far = [], []
    for l in bins:
        v = np.abs(X_m[k & (slope >= l) & (slope < l + .004)])
        if len(v) > 60: mid.append(l + .002); far.append(np.median(v))
    print("side", [round(float(v), 1) for v in far][::4]); far = np.convolve(np.pad(far, 2, mode="edge"), np.ones(5) / 5, "valid"); wall = np.where(here, F * np.interp(slope, mid, far) / np.maximum(side, 1), wall).astype(np.float32)
# poles and wires: how much light they let through; everything without them. The bushes' upper edge, without the poles that stand in them
top = np.full(w, h); K = np.ones((15, 15), np.uint8)
for x in range(w):
    q = np.flatnonzero(veg[560:, x] > .02); top[x] = 560 + q[0] if len(q) else 672
pad = np.pad(top, 45, mode="edge"); even = np.array([np.percentile(pad[x:x + 91], 60) for x in range(w)]); lone = (top < even - 6); lone = cv2.dilate(lone.astype(np.uint8)[None], np.ones((1, 5), np.uint8))[0].astype(bool)
lum = cv2.cvtColor(P.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) + 1; shut = cv2.morphologyEx(cv2.GaussianBlur(lum, (0, 0), .6), cv2.MORPH_CLOSE, K)
k = (xx > X0 + 60) & (yy > 380) & (yy < even[None] + 1); q = np.where(k, 1 - np.minimum(lum / shut, 1), 0); q = np.where((yy > 585) | (np.abs(xx - 1619.5) < 34) & (yy > 484) | (np.abs(xx - 1347.5) < 24) & (yy > 566), q, 0); poles = np.where(q > .14, np.minimum(q * 1.12, .94), 0).astype(np.float32)
# the wires: hung from pole to pole in space, the sag and height that lie on the painted ones
XQ = (1619.5 - X0) * 129.0 / F; dark_line = cv2.morphologyEx(cv2.GaussianBlur(lum, (0, 0), .8), cv2.MORPH_BLACKHAT, np.ones((9, 9), np.uint8)) / (lum + 4)


def wire(i, u, H, sag, off, d):                                                 # a point between pole i and the next one nearer to us
    z = 129.0 + 90 * i - 90 * u - d; ok = z > 6; z = np.maximum(z, 6); return X0 + (XQ + off) * F / z, YH - (H - 4 * sag * u * (1 - u)) * F / z, ok


best = []
for off in (-1.15, 1.15):
    top3 = (0, 8.4, 2.0)
    for H in np.arange(7.6, 9.6, .1):
        for sag in np.arange(.4, 5, .15):
            v = 0
            for i, us in ((0, np.linspace(.03, .2, 60)), (1, np.linspace(.05, .95, 160))):
                x, y, ok = wire(i, us, H, sag, off, 0); ok = (x < w - 3) & (y > 5); v += dark_line[y[ok].astype(int), x[ok].astype(int)].mean() if ok.any() else 0
            if v > top3[0]: top3 = (v, H, sag)
    best.append((off, top3[1], top3[2])); print("wire", off, [round(float(v), 3) for v in top3])


def wires(d, thick=1):
    m = np.zeros((h, w), np.uint8)
    for off, H, sag in best:
        for i in range(-1, 6):
            x, y, ok = wire(i, np.linspace(0, 1, 60), H, sag, off, d); pts = np.stack([x, y], 1)[ok]
            if len(pts) > 1: cv2.polylines(m, [np.int32(np.round(np.clip(pts, -3000, 6000) * 16))], False, 255, thick, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255


for x in range(int(X0) + 60, w):                                                 # a pole goes on down behind the bushes
    t = int(even[x])
    if poles[t - 14:t - 3, x].mean() > .3: poles[t - 3:t + 12, x] = poles[t - 14:t - 3, x].mean()
gone = cv2.dilate((poles > .02).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) | ((wires(0, 9) > .1) & (xx > 1236) & (yy < 640)) | ((np.abs(xx - 659.5) < 12) & (yy > 630) & (yy < 716))


def heal(img, m):                                                               # across for upright things, down for wires and cross arms
    o = img.copy()
    for y in np.flatnonzero(m.any(1)):
        e = np.flatnonzero(np.diff(np.r_[0, m[y].astype(np.int8), 0]))
        for u, v in zip(e[::2], e[1::2]):
            if v - u <= 26 and u > 2 and v < w - 3:
                A, B = img[y, max(u - 3, 0):u].mean(0), img[y, v:v + 3].mean(0); t = (np.arange(v - u) + .5) / (v - u); o[y, u:v] = A * (1 - t[:, None]) + B * t[:, None] if o.ndim > 2 else A * (1 - t) + B * t
            else:
                for x in range(u, v):
                    y1, y2 = y, y
                    while m[y1, x]: y1 -= 1
                    while m[y2, x]: y2 += 1
                    t = (y - y1) / (y2 - y1); o[y, x] = img[y1 - 1] [x] * (1 - t) + img[y2 + 1][x] * t
    return o


k = gone & (yy < even[None] - 1); clean = heal(P, k); k = smooth(k, 1.5)[..., None]; clean = (clean * (1 - k) + cv2.GaussianBlur(clean, (0, 0), 3) * k).astype(np.float32); vg = veg.copy()
for x in range(w):                                                               # the hill behind, drawn on below the bushes; the bushes without the poles
    t = int(even[x]); clean[t - 1:h, x] = clean[t - 12:t - 3, x].mean(0)
    if lone[x] or gone[t - 6:t, x].any(): vg[:t, x] = 0
m = np.zeros((h, w), np.float32); m[yy >= even[None]] = 1; m = smooth(m, 2)[..., None]; clean = (cv2.GaussianBlur(clean, (0, 0), 3) * m + clean * (1 - m)).astype(np.float32)
under = smooth(yy > YH + 3, 1.2)[..., None]; clean = clean * (1 - under) + P * under
pz = [(x, round(float(np.median(Z[int(even[x]) - 22:int(even[x]) - 8, x])), 0)) for x in np.flatnonzero(lone & (np.arange(w) > X0 + 200))[::6]]; print("poles stand at", pz[-12:])
XP = 0
for x, z in pz[-12:]:
    if 40 < z < 1500: XP = (x + .5 - X0) * z / F
XP = XP or 22.0; print("poles %.1f m beside the middle" % XP)
# the road without its dashes; their paint is that of the yellow line in the same row
road = P.copy(); xa, xb = -.012, .108; edge = lambda X, y: X0 + X * (y - YH) * F / FH; line = np.zeros((h, 3), np.float32)
for y in range(int(YH) + 6, h):
    l, e = int(edge(xa, y + .5) - 3), int(edge(xb, y + .5) + 3) + 1; n = max(3, (e - l) // 2); t = np.linspace(0, 1, e - l)[:, None]; road[y, l:e] = P[y, l - n:l].mean(0) * (1 - t) + P[y, e:e + n].mean(0) * t
    c0 = max(0, l - max(12, (e - l) * 6)); warm = P[y, c0:l - 2, 2] - P[y, c0:l - 2, 0]; k = max(3, (e - l) // 3); line[y] = P[y, c0 + np.argsort(warm)[-k:]].mean(0)
line = cv2.blur(line[:, None], (1, 5))[:, 0]; grit = smooth(np.random.default_rng(3).normal(size=(h, w)), .8) * .1 + 1
seen = np.flatnonzero(np.abs(P[700:900, 966:978, 2].mean(1) - road[700:900, 966:978, 2].mean(1)) > 8); D0 = FH / (700 + seen.max() + 1 - YH) if len(seen) else 8.0; print("nearest dash starts at %.2f m" % D0, len(seen))
bare = P.copy()
for y in range(630, 716): bare[y, 645:674] = np.linspace(P[y, 642], P[y, 676], 29); vg[y, 645:674] = np.linspace(vg[y, 642], vg[y, 676], 29)
for u, v in ((1019, 1043), (889, 905)):                                          # two small posts that stood in the car's light
    for y in range(646, 689): e = np.linspace(P[y, u - 2], P[y, v + 1], v - u); P[y, u:v] = e; bare[y, u:v] = e; clean[y, u:v] = e; road[y, u:v] = e
rgba = np.dstack([bare * vg[..., None], vg * 255]).astype(np.float32); y0, y1 = 380, 900; gx, gy = xx + .5 - X0, yy + .5 - YH; zp = (F * XP / np.maximum(gx, 1)).astype(np.float32); s = s.astype(np.float32)


def dashes(d):
    m = np.zeros((h, w), np.float32)
    for n in range(-6, 14):
        a, b = D0 + 12 * n - d, D0 + 12 * n + 3.0 - d
        if b < 1.2 or a > 150: continue
        a = max(a, 1.15); u, v = YH + FH / b, YH + FH / a; pts = np.float32([[edge(xa, u), u], [edge(xb, u), u], [edge(xb, v), v], [edge(xa, v), v]]); one = np.zeros((h, w), np.uint8)
        cv2.fillPoly(one, [np.int32(np.round((pts - .5) * 16))], 255, cv2.LINE_AA, 4); m = np.maximum(m, one.astype(np.float32) / 255)
    return m


def frame(f, subs=4):
    t0 = f / 24; acc = 0; c = np.s_[y0:y1]
    for i in range(subs):
        d = V * (t0 + i / subs * .5 / 24); r = (wall / (wall + d * s))[c]; g = cv2.remap(rgba, np.float32(X0 + gx[c] * r - .5), np.float32(YH + gy[c] * r - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); al = np.clip(g[..., 3:] / 255, 0, 1)
        r = np.where(xx > X0 + 60, zp / (zp + d * s), 1).astype(np.float32)[c]; px = cv2.remap(poles, np.float32(X0 + gx[c] * r - .5), np.float32(YH + gy[c] * r - .5), cv2.INTER_LINEAR); im = clean[c] * (1 - np.clip(np.maximum(px, .34 * wires(d)[c]), 0, 1)[..., None])
        for n in range(3):                                                       # reflector posts
            zz = 86 + 60 * n - d; x = X0 - 298 * 86 / zz; wd = .13 * F / zz / 2; top, foot = YH - (1.25 - FH / F) * F / zz, YH + FH / zz
            a = np.clip(wd + .5 - np.abs(xx[c] + .5 - x), 0, 1) * np.clip(yy[c] + 1 - top, 0, 1) * np.clip(foot - yy[c], 0, 1); im = im * (1 - a[..., None]) + np.float32([62, 54, 47]) * a[..., None]
        acc = acc + (im * (1 - al) + np.clip(g[..., :3], 0, 255)) / subs
    full = clean.copy(); full[c] = acc; base = smooth(isroad | (s <= 0), .7)[..., None]; full = full * (1 - base) + np.where(isroad[..., None], road, P) * base
    m = sum(dashes(V * (t0 + i / 8 * .5 / 24)) for i in range(8))[..., None] / 8
    return np.clip(full * (1 - m) + line[:, None] * grit[..., None] * m, 0, 255)


if len(sys.argv) > 3:
    fs = [int(v) for v in sys.argv[3].split(",")]; cv2.imwrite(sys.argv[4], np.vstack([cv2.resize(np.clip((frame(f) / 255) ** 2.2 * 2.2, 0, 1) ** (1 / 2.2) * 255, (1280, 720), interpolation=cv2.INTER_AREA) for f in fs])); sys.exit()
N = int(sys.argv[2]); o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "24", "-i", "-", "-an", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv444p10le",
    "-c:v", "libx264", "-crf", "10", "-preset", "fast", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", sys.argv[1]], stdin=subprocess.PIPE)
rg = np.random.default_rng(5)
for f in range(N): o.stdin.write(np.clip(frame(f) + rg.uniform(0, 1, (h, w, 1)), 0, 255).astype(np.uint8).tobytes())
o.stdin.close(); print("done", o.wait())
