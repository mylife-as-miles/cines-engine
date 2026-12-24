"""Zoomed (2x nearest) detail of Lanczos | Lanczos+unsharp | model, plus a 3-frame strip of the model for flicker.
python3 zoom.py SPEC_JSON NAME x0 y0 OUT.png [--strip]
"""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare as C

spec = {r['name']: r for r in json.load(open(sys.argv[1]))}
r = spec[sys.argv[2]]
x0, y0 = int(sys.argv[3]), int(sys.argv[4])
out = sys.argv[5]
strip = '--strip' in sys.argv
box = [x0, y0, x0 + 260, y0 + 200]
n = r['frame']
n0, n1 = n - 2, n + 2
segs = []
for sh in (False, True):
    p = os.path.join(C.D, f"_zseg_{int(sh)}.mp4")
    C.lanczos_segment(r['src'], n0, n1, p, sh)
    segs.append(p)
L = C.frames(segs[0], 0, 4, box)
U = C.frames(segs[1], 0, 4, box)
mo = r.get('model_offset', 0)
M = C.frames(r['model'], n0 - mo, n1 - mo, box)
for p in segs:
    os.remove(p)
z = lambda a: Image.fromarray(a).resize((520, 400), Image.NEAREST)
if strip:
    ims = [z(L[2]), z(L[3]), z(M[2]), z(M[3])]
    labels = ['Lanczos f', 'Lanczos f+1', 'model f', 'model f+1']
else:
    ims = [z(L[2]), z(U[2]), z(M[2])]
    labels = ['Lanczos', 'Lanczos+unsharp', 'model']
s = Image.new('RGB', (len(ims) * 528, 400), (20, 20, 20))
for i, (im, t) in enumerate(zip(ims, labels)):
    s.paste(im, (i * 528, 0))
    ImageDraw.Draw(s).text((i * 528 + 6, 4), t, fill=(255, 230, 0))
s.save(out)
print(out)
