import os, sys
S=os.environ["S"]; RT=os.environ["ROOT"]
sys.path[:0]=[RT+"/scenes/stages", RT+"/scenes", RT+"/../noir-kit", S]
import numpy as np
import lake_town_first as F
F.ll.render_layers = lambda render, *a, **k: {n: np.full((90,160,3), .2, np.float32) for n in ("base","beacon_red","beacon_blue")}
F.ll.develop = lambda layers, gains, ev, path, **k: print(os.path.basename(path), gains, ev)
for n in ("driveway_dawn_car1","driveway_dawn_car1_red","driveway_dawn_car1_blue"):
    F.film(None, S+f"/y/{n}.png", 24, (1600,900), asked=n, exposure=-0.4, noise_threshold=.03)
