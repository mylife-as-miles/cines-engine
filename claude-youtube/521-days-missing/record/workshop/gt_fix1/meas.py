import sys, numpy as np
from PIL import Image
D = "/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/game_table/"
pre = sys.argv[1]
s = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
boxes = {'girl': (130, 175, 235, 320), 'other': (352, 395, 220, 305), 'parent': (553, 607, 180, 295), 'block': (742, 808, 172, 285)}
for f in [f'{pre}_chain_4.png', f'{pre}_chain_4_graded.png', f'{pre}_chain_0.png', f'{pre}_chain_0_graded.png']:
    a = np.asarray(Image.open(D + f).convert('RGB')).astype(float)
    print(f)
    for name, (x0, x1, y0, y1) in boxes.items():
        x0, x1, y0, y1 = [int(round(v * s)) for v in (x0, x1, y0, y1)]
        r = a[y0:y1, x0:x1]
        lum = r.mean(2)
        sat = (r.max(2) - r.min(2))
        idx = np.unravel_index(np.argmax(sat), sat.shape)
        print(f'  {name}: p50 {np.percentile(lum,50):.0f} p90 {np.percentile(lum,90):.0f} p99.9 {np.percentile(lum,99.9):.0f} maxsat {sat.max():.0f} at {idx[1]+x0},{idx[0]+y0} rgb {r[idx]} n_sat>30 {(sat>30).sum()}')
