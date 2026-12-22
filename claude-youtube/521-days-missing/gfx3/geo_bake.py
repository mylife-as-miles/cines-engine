"""Bake the map's land once: real elevation, real water and state lines, in the film's map projection.

    <gfx python> gfx3/geo_bake.py fetch      # elevation tiles (Terrain Tiles on AWS, open data) into out/gfx3/geo/
    <gfx python> gfx3/geo_bake.py bake       # height, colour and light textures into out/gfx3/geo/*.npy

Three sheets: "far" (western North America, 1.6 km a pixel, only ever seen in the distance), "wide" (Oregon to Utah,
0.3 km) and "near" (eastern Oregon, 0.05 km). Units are kilometres in
the projection of gfx/data/map_region.json (spherical Lambert conformal conic), x east, y DOWN, like that file.
Colour is by landscape, not from a satellite picture: wet forest west of the Cascades, sage and gold in the high desert,
farm green along the Snake, white salt, red rock in southern Utah, conifer and stone and snow with height.
Sources: elevation from Terrain Tiles (Mapzen/Tilezen; USGS 3DEP and SRTM, public domain); water and borders from Natural
Earth (public domain).
"""
import json, math, subprocess, sys
from pathlib import Path
import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GEO = ROOT / "out/gfx3/geo"
RAD = math.pi / 180
SHEETS = {"wide": dict(z=9, km=0.30, box=(-880.0, -420.0, 600.0, 760.0)),
          "near": dict(z=11, km=0.05, box=(-296.0, -166.0, -148.0, -28.0)),
          "far": dict(z=6, km=1.6, box=(-2500.0, -1750.0, 2300.0, 2050.0))}
TILES = {9: (47.2, 36.6, -125.2, -107.8), 11: (45.1, 43.7, -118.3, -116.2), 6: (62.0, 20.0, -160.0, -80.0)}


class LCC:
    def __init__(s, lon0=-114.5, lat0=43.5, lat1=41.0, lat2=46.0, R=6371.0):
        f = lambda a: math.tan(math.pi / 4 + a * RAD / 2)
        s.n = math.log(math.cos(lat1 * RAD) / math.cos(lat2 * RAD)) / math.log(f(lat2) / f(lat1))
        s.F = R * math.cos(lat1 * RAD) * f(lat1) ** s.n / s.n
        s.r0, s.lon0 = s.F / f(lat0) ** s.n, lon0

    def fwd(s, lon, lat):
        r = s.F / np.tan(np.pi / 4 + np.asarray(lat) * RAD / 2) ** s.n
        th = s.n * (np.asarray(lon) - s.lon0) * RAD
        return r * np.sin(th), -(s.r0 - r * np.cos(th))

    def inv(s, x, y):
        dy = s.r0 + y                                  # y is down
        r = np.sqrt(x * x + dy * dy)
        return s.lon0 + np.arctan2(x, dy) / s.n / RAD, (2 * np.arctan((s.F / r) ** (1 / s.n)) - np.pi / 2) / RAD


def merc(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - np.arcsinh(np.tan(np.asarray(lat) * RAD)) / np.pi) / 2 * n


def tile_range(z):
    n, s, w, e = TILES[z]
    x0, y0 = merc(w, n, z); x1, y1 = merc(e, s, z)
    return range(int(x0), int(x1) + 1), range(int(y0), int(y1) + 1)


def fetch():
    rows = []
    for z in TILES:
        (GEO / f"z{z}").mkdir(parents=True, exist_ok=True)
        xs, ys = tile_range(z)
        for x in xs:
            for y in ys:
                f = GEO / f"z{z}/{x}_{y}.png"
                if not f.exists():
                    rows.append(f'url="https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"\noutput="{f}"\n')
    if rows:
        (GEO / "list.txt").write_text("".join(rows))
        subprocess.run(["curl", "-sS", "-Z", "--parallel-max", "12", "--fail", "--retry", "2", "-K", str(GEO / "list.txt")], check=True)
    print("tiles", len(rows))


def height(sheet):
    d = SHEETS[sheet]; z = d["z"]
    xs, ys = tile_range(z)
    M = np.zeros((len(ys) * 256, len(xs) * 256), np.float32)
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            p = cv2.imread(str(GEO / f"z{z}/{x}_{y}.png"))[..., ::-1].astype(np.float32)
            M[j * 256:j * 256 + 256, i * 256:i * 256 + 256] = p[..., 0] * 256 + p[..., 1] + p[..., 2] / 256 - 32768
    x0, y0, x1, y1 = d["box"]; km = d["km"]
    w, h = int((x1 - x0) / km), int((y1 - y0) / km)
    H = np.zeros((h, w), np.float32); lon_all = np.zeros((h, w), np.float32); lat_all = np.zeros((h, w), np.float32)
    P = LCC(); gx = x0 + (np.arange(w) + .5) * km
    for a in range(0, h, 512):
        b = min(h, a + 512)
        X, Y = np.meshgrid(gx, y0 + (np.arange(a, b) + .5) * km)
        lon, lat = P.inv(X, Y); mx, my = merc(lon, lat, z)
        H[a:b] = cv2.remap(M, ((mx - xs[0]) * 256 - .5).astype(np.float32), ((my - ys[0]) * 256 - .5).astype(np.float32),
                           cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        lon_all[a:b], lat_all[a:b] = lon, lat
    return H, lon_all, lat_all


def fill(shape, sheet, rings, lines=(), width=1.0):
    """Coverage of closed rings and stroked lines, anti-aliased, from km coordinates."""
    d = SHEETS[sheet]; x0, y0 = d["box"][:2]; km = d["km"]
    A = np.zeros(shape, np.uint8)
    q = lambda r: np.round(((np.asarray(r, np.float64).reshape(-1, 2) - (x0, y0)) / km) * 16).astype(np.int32)
    if rings:
        cv2.fillPoly(A, [q(r) for r in rings if len(r) >= 6], 255, cv2.LINE_AA, 4)
    for ln in lines:
        cv2.polylines(A, [q(ln)], False, 255, max(1, int(round(width / km))), cv2.LINE_AA, 4)
    return A.astype(np.float32) / 255


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def noise(shape, cell, seed, octaves=4):
    rng = np.random.default_rng(seed); out = np.zeros(shape, np.float32); amp = 1.0; tot = 0
    for _ in range(octaves):
        g = rng.random((int(shape[0] / cell) + 3, int(shape[1] / cell) + 3)).astype(np.float32)
        out += amp * cv2.resize(g, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC); tot += amp
        amp *= .55; cell = max(1.5, cell / 2.1)
    return out / tot


def lin(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)


def bake(sheet, data):
    d = SHEETS[sheet]; km = d["km"]
    H, lon, lat = height(sheet); shp = H.shape
    print(sheet, shp, float(H.min()), float(H.max()), flush=True)
    sea = np.zeros(shp, np.float32)
    if sheet != "near":
        n, lab, st, _ = cv2.connectedComponentsWithStats((H <= 0.5).astype(np.uint8))
        big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); sea = (lab == big).astype(np.float32)
    lakes = fill(shp, sheet, [r for L in data["lakes"] for r in L["rings"]])
    rivers = fill(shp, sheet, [], [l for R in data["rivers"] for l in R["lines"]], width=1.1 if sheet != "near" else .16)
    if sheet == "near":                                # the survey data is dead flat on standing water: that is the river
        rngv = cv2.dilate(H, np.ones((5, 5))) - cv2.erode(H, np.ones((5, 5)))
        flat = cv2.morphologyEx((rngv < .35).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3)))
        n, lab, st, _ = cv2.connectedComponentsWithStats(flat)
        keep = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 260])
        rivers = np.maximum(rivers * 0, cv2.GaussianBlur(cv2.dilate(keep.astype(np.float32), np.ones((3, 3))), (0, 0), .8))
        lakes = lakes * 0
    water = np.clip(np.maximum.reduce([sea, lakes, rivers]), 0, 1)
    # ---- shape: slope, aspect-free relief at two scales, valley and ridge
    k = 1000 * km
    gx = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3) / (8 * k); gy = cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3) / (8 * k)
    slope = np.sqrt(gx * gx + gy * gy); del gx, gy
    blur = lambda A, s: cv2.resize(cv2.GaussianBlur(cv2.resize(A, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), max(.6, s / km / 4)), (shp[1], shp[0]), interpolation=cv2.INTER_LINEAR)
    r1, r2 = (4.0, 18.0) if sheet != "near" else (.9, 5.0)
    d1, d2 = H - blur(H, r1), H - blur(H, r2)
    ao = np.clip(1 + d1 / (520 if sheet != "near" else 260), .45, 1.12) * np.clip(1 + d2 / (1500 if sheet != "near" else 900), .55, 1.12)
    n1 = noise(shp, 60 if sheet != "near" else 160, 3, 6) - .5; n2 = noise(shp, 9 if sheet != "near" else 22, 5, 4) - .5
    # ---- pigment by landscape
    h = H + 420 * n1
    casc = lambda la: -121.7 + .06 * (la - 44)                          # the Cascade crest, roughly
    west = sm(.55, -.55, lon - casc(lat) + .9 * n1)
    sage, gold, tan = lin("#a59a5f"), lin("#dcb35f"), lin("#c48f6a")
    moss, forest, fir = lin("#4f8a3c"), lin("#1f6a3f"), lin("#154a37")
    stone, snow, farm = lin("#8d7f86"), lin("#f3f1f6"), lin("#7fae3e")
    rust, coral, salt, lava = lin("#b4482a"), lin("#dd7a4c"), lin("#f1e3da"), lin("#5b4a50")
    mix = lambda A, B, m: A + (B - A) * m[..., None]
    C = mix(np.broadcast_to(gold, shp + (3,)).copy(), np.broadcast_to(sage, shp + (3,)), sm(-.12, .24, n1 + .5 * n2))
    C = mix(C, tan, .7 * sm(.0, .30, slope + .2 * n2) * (1 - west))
    trees = sm(1450, 1900, h - 130 * (44 - lat)) * sm(3300, 2850, h) * sm(-.25, .12, n2 + .9 * slope)
    C = mix(C, forest, .92 * trees * (1 - west)); C = mix(C, fir, .5 * trees * sm(2000, 2600, h))
    C = mix(C, np.broadcast_to(moss, C.shape) * (1 - .35 * sm(-.1, .2, n1))[..., None] + forest * (.35 * sm(-.1, .2, n1))[..., None], west)
    C = mix(C, fir, west * .75 * sm(350, 1300, h))
    red = sm(39.6, 38.2, lat + .8 * n1) * sm(-113.6, -112.2, lon) * sm(2700, 2100, h)
    C = mix(C, coral, .9 * red); C = mix(C, rust, red * sm(.02, .22, slope + .25 * n2))
    flat_salt = sm(1345, 1295, H + 40 * n1) * sm(-112.75, -113.1, lon) * sm(-114.35, -114.05, lon) * sm(39.9, 40.3, lat) * sm(41.55, 41.2, lat) * sm(.012, .004, slope)
    C = mix(C, salt, .95 * flat_salt)
    snake = sm(1350, 1150, H) * sm(-117.3, -116.6, lon) * sm(-111.6, -112.6, lon) * sm(41.9, 42.4, lat) * sm(44.3, 43.9, lat) * sm(.02, .006, slope)
    C = mix(C, farm, .8 * snake * sm(-.12, .1, n2)); C = mix(C, lava, .65 * snake * sm(.12, .25, n1))
    low = sm(900, 720, H) * sm(.05, .015, slope) * (1 - west) * sm(-118.5, -117.4, lon)
    C = mix(C, farm, .75 * low * sm(-.2, .1, n2))
    C = mix(C, stone, sm(2750, 3100, h) * .8 + .5 * sm(.42, .8, slope)); C = mix(C, snow, sm(2950, 3250, h + 260 * n2 - 900 * slope))
    C *= (1 + .55 * n2 + .25 * n1)[..., None]
    # ---- water: depth by distance from the shore; the Great Salt Lake's north arm really is pink
    dist = cv2.distanceTransform((water > .5).astype(np.uint8), cv2.DIST_L2, 5) * km
    shallow, deep = lin("#2fb3b0"), lin("#0b3f7d")
    if sheet != "near":
        W = shallow + (deep - shallow) * sm(.2, 9, dist)[..., None]
        W = W + (lin("#0a2f66") - W) * (sea * sm(8, 60, dist))[..., None]
        arm = sm(41.17, 41.24, lat) * sm(-113.3, -113.0, lon) * sm(-112.0, -112.2, lon) * sm(41.95, 41.8, lat)
        W = W + (lin("#d86f86") - W) * (.85 * arm)[..., None]
    else:
        W = lin("#1f8f9c") + (lin("#0d4f86") - lin("#1f8f9c")) * sm(.05, .5, dist)[..., None]
    C = C + (W - C) * water[..., None]
    if sheet == "far":                                 # drier south, greener north, forest on both coasts: broad strokes only
        pass
    z = H * (1 - sea) / 1000
    g = np.stack([cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / (8 * km), -cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / (8 * km)], -1)
    np.save(GEO / f"{sheet}_g.npy", g.astype(np.float16))                              # rise per km, east and north
    np.save(GEO / f"{sheet}_h.npy", (H * (1 - sea) / 1000).astype(np.float16))       # km
    np.save(GEO / f"{sheet}_c.npy", (np.clip(np.concatenate([np.sqrt(np.clip(C, 0, 1)), np.clip(ao / 1.25, 0, 1)[..., None]], -1), 0, 1) * 255).astype(np.uint8))
    np.save(GEO / f"{sheet}_w.npy", (water * 255).astype(np.uint8))


if __name__ == "__main__":
    if "fetch" in sys.argv: fetch()
    if "bake" in sys.argv:
        data = json.loads((ROOT / "gfx/data/map_region.json").read_text())
        P = LCC(); print("check huntington", P.fwd(-117.2656, 44.3508), data["places"]["huntington"])
        for s in ([a for a in sys.argv if a in SHEETS] or SHEETS): bake(s, data)
