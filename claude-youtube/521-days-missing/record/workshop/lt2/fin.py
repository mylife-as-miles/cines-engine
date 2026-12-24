import os, sys
S=os.environ["S"]; RT=os.environ["ROOT"]
sys.path[:0]=[RT+"/scenes/stages", RT+"/scenes", RT+"/../noir-kit", S]
import numpy as np
import lake_town_light as L
for sea in ("aug","may"):
    n=len(L.SUNS[sea]); r=np.random.RandomState(1)
    lay={k: r.uniform(0,.4,(90,160,3)).astype(np.float32) for k in ["sky_a","sky_b","air","lamp"]+[f"sun{i}" for i in range(n)]}
    os.makedirs(S+"/y/fin",exist_ok=True)
    L.develop(sea, lay, f"{S}/y/fin/color_year_{sea}.png", -0.2, deliver=(1920,1080))
