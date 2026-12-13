import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src, out, S = sys.argv[1], sys.argv[2], sys.argv[3]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.int16)
h, w, _ = im.shape
lum = (0.299*im[...,0] + 0.587*im[...,1] + 0.114*im[...,2])
border = np.concatenate([im[:20].reshape(-1,3), im[-20:].reshape(-1,3), im[:, :20].reshape(-1,3), im[:, -20:].reshape(-1,3)])
paper = np.median(border, axis=0)
dist = np.sqrt(((im - paper)**2).sum(-1))
# 1. guide lines: rows that are dark across most of the width
dark = lum < 90
def longest_run(row):
    d = np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))
    s, e = np.where(d == 1)[0], np.where(d == -1)[0]
    return int((e - s).max()) if len(s) else 0
runs = np.array([longest_run(dark[y]) for y in range(h)])
linerows = np.where(runs > 150)[0]
bands = []
for r in linerows:
    if bands and r <= bands[-1][1] + 2: bands[-1][1] = r
    else: bands.append([r, r])
bands = [bd for bd in bands if bd[1] - bd[0] <= 8]
clean = im.copy()
removed = 0
for y0, y1 in bands:
    a, b = max(0, y0-2), min(h-1, y1+2)
    ya, yb = max(0, a-3), min(h-1, b+3)
    cols = (lum[ya] > 100) & (lum[yb] > 100)
    for k, yy in enumerate(range(a, b+1)):
        f = (k+1)/(b-a+2)
        clean[yy, cols] = (im[ya, cols]*(1-f) + im[yb, cols]*f).astype(np.int16)
    removed += int(cols.sum())
cl = clean
cdist = np.sqrt(((cl - paper)**2).sum(-1))
clum = (0.299*cl[...,0] + 0.587*cl[...,1] + 0.114*cl[...,2])
fg = (cdist > 28).astype(np.uint8) * 255
m = Image.fromarray(fg, 'L').filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3))
seeds = {'officer': (420, 1000), 'gingerbread': (1080, 900), 'child': (1640, 1100), 'father': (2100, 1100)}
figs = {}
for name, seed in seeds.items():
    mm = m.copy()
    assert mm.getpixel(seed) == 255, (name, seed, mm.getpixel(seed))
    ImageDraw.floodfill(mm, seed, 128)
    comp = (np.asarray(mm) == 128)
    # fill enclosed holes (light fills such as the scarf, the icing, the eyes)
    inv = Image.fromarray(np.pad(np.where(comp, 0, 255).astype(np.uint8), 1, constant_values=255), 'L').copy()
    ImageDraw.floodfill(inv, (0, 0), 128)
    holes = (np.asarray(inv)[1:-1, 1:-1] == 255)
    comp = comp | holes
    ys, xs = np.where(comp)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    figs[name] = dict(comp=comp, box=(int(x0), int(y0), int(x1), int(y1)))
# measurements
def lowest_dark(comp):
    ys = np.where((clum < 75) & comp)[0]; return int(ys.max())
r, g, b = cl[...,0], cl[...,1], cl[...,2]
navy = (b > r + 15) & (clum < 110)
fur = (r > 165) & (g > 110) & (g < 175) & (b < 135) & (r - b > 50)
meas = {}
for name, f in figs.items():
    comp = f['comp']; x0, y0, x1, y1 = f['box']
    sole = lowest_dark(comp)
    top = int(np.where(comp & (cdist > 40))[0].min())
    meas[name] = dict(top=top, sole=sole, box=f['box'])
# officer cap crown: topmost navy pixel inside the officer
oc = figs['officer']['comp']; meas['officer']['cap'] = int(np.where(oc & navy)[0].min())
# father crown: topmost fur pixel in the central third of his head columns
fc = figs['father']['comp']; x0, _, x1, _ = figs['father']['box']
cx = (x0 + x1)//2; band = np.zeros_like(fc); band[:, cx-60:cx+60] = True
meas['father']['crown'] = int(np.where(fc & fur & band)[0].min())
cc = figs['child']['comp']; x0, _, x1, _ = figs['child']['box']
cx = (x0 + x1)//2; band = np.zeros_like(cc); band[:, cx-40:cx+40] = True
meas['child']['crown'] = int(np.where(cc & fur & band)[0].min())
gbH = meas['gingerbread']['sole'] - meas['gingerbread']['top']
rel = {k: None for k in meas}
rel['officer'] = dict(cap=(meas['officer']['sole']-meas['officer']['cap'])/gbH, tips=(meas['officer']['sole']-meas['officer']['top'])/gbH)
rel['father'] = dict(crown=(meas['father']['sole']-meas['father']['crown'])/gbH, tips=(meas['father']['sole']-meas['father']['top'])/gbH)
rel['child'] = dict(crown=(meas['child']['sole']-meas['child']['crown'])/gbH, buds=(meas['child']['sole']-meas['child']['top'])/gbH)
print({k: v['box'] for k, v in figs.items()}); print('paper', paper, 'line bands', bands, 'px removed', removed)
print('as drawn, relative to H:', json.dumps(rel))
# targets (C00 scale table): officer cap 0.75 H, father crown 0.80 H, child crown 0.45 H, Gingerbread 1.00 H
H = 900.0; base = 1330
targets = {'officer': ('cap', 0.75), 'gingerbread': ('top', 1.00), 'child': ('crown', 0.45), 'father': ('crown', 0.80)}
canvas = Image.new('RGB', (w, h), tuple(int(v) for v in paper))
cimg = Image.fromarray(cl.astype(np.uint8), 'RGB')
pieces = []
for name in ['officer', 'gingerbread', 'child', 'father']:
    key, t = targets[name]; mz = meas[name]
    cur = mz['sole'] - mz[key]
    s = t * H / cur
    x0, y0, x1, y1 = figs[name]['box']
    pad = 6
    bx = (max(0, x0-pad), max(0, y0-pad), min(w, x1+pad+1), min(h, y1+pad+1))
    rgb = cimg.crop(bx)
    a = Image.fromarray((figs[name]['comp'][bx[1]:bx[3], bx[0]:bx[2]]*255).astype(np.uint8), 'L').filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    nw, nh = round(rgb.width*s), round(rgb.height*s)
    pieces.append((name, s, rgb.resize((nw, nh), Image.LANCZOS), a.resize((nw, nh), Image.LANCZOS), (mz['sole']-bx[1])*s, (x1-x0)*s, (x0-bx[0])*s))
total = sum(p[5] for p in pieces); gap = (w - total) / 5
x = gap
report = {}
for name, s, rgb, a, sole_off, fw, left_off in pieces:
    px, py = round(x - left_off), round(base - sole_off)
    canvas.paste(rgb, (px, py), a)
    report[name] = dict(scale=round(s, 3))
    x += fw + gap
canvas.save(out)
# check: re-measure on the output
o = np.asarray(canvas).astype(np.int16); od = np.sqrt(((o-paper)**2).sum(-1))
print('scales', json.dumps(report))
json.dump(dict(as_drawn=rel, scales=report, H=H, baseline=base), open(f'{S}/c00_paste.json', 'w'), indent=1)
