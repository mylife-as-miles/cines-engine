import numpy as np
def norm(v): v=np.array(v,float); return v/np.linalg.norm(v)
def project(cam, p, W=1280, H=720):
    loc, aim, lens = np.array(cam["loc"],float), np.array(cam["aim"],float), cam["lens"]
    f = norm(aim - loc); r = norm(np.cross(f, [0,0,1])); u = np.cross(r, f)
    d = np.array(p,float) - loc; z = d @ f
    if z <= 0: return None
    return (round(W/2 + (d@r)/z*lens/36*W,1), round(H/2 - (d@u)/z*lens/36*W,1), round(z,3))
PLATE=0.302; SX=1.23; WALL_Y=2.55; LEDGE=1.06; WORK=0.92
CAM = {
 "wide": dict(loc=(4.4, -4.9, 2.10), aim=(-3.0, 1.0, 1.15), lens=27),
 "scale": dict(loc=(1.60, -1.98, 0.95), aim=(1.46, 0.46, 0.67), lens=46),
 "profile": dict(loc=(5.2, -0.38, 1.52), aim=(0.3, 0.2, 0.9), lens=45),
 "shoulder": dict(loc=(0.3, 1.68, 1.53), aim=(0.25, -0.3, 1.261), lens=50),
}
