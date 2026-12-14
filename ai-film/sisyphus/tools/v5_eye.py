"""Register the live eyelids to C1, ink the eye, then paint out to the edges.

The take opens on a nearly still eye. Use its first 20 exposures to carry
the last live frame through to the cel. The pupil stays centred throughout.
"""
import cv2
import numpy as np


def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3 - 2*t)


def registration():
    # Drawn locations and their live counterparts. The inner and outer
    # corners move in opposite directions. Pin the iris and picture edges.
    pairs = np.float64([
        (610,715,555,530), (745,531,708,411), (910,417,883,369),
        (1040,410,1050,367), (1167,638,1100,755), (1060,742,978,866),
        (850,775,800,757), (720,762,662,644),
        (965,550,969,550), (850,551,868,535), (998,674,979,720),
        (355,524,292,375), (828,184,782,175), (1190,154,1304,165),
        (1468,633,1530,650)] +
        [(x,y,x,y) for x in (0, 480, 960, 1440, 1920) for y in (0,1080)] +
        [(x,540,x,540) for x in (0,1920)])
    p = pairs[:,:2] / 500
    def kernel(q):
        d = ((q[:, None, :] - p)**2).sum(axis=-1)
        return d * np.log(d + 1e-10)
    poly = np.column_stack([np.ones(len(p)), p])
    system = np.block([[kernel(p) + .008*np.eye(len(p)), poly],
                       [poly.T, np.zeros((3,3))]])
    a = np.linalg.solve(system, np.vstack([pairs[:,2:] - pairs[:,:2], np.zeros((3,2))]))
    q = np.mgrid[0:1080:8,0:1920:8][::-1].reshape(2,-1).T / 500
    displacement = np.column_stack([kernel(q),np.ones(len(q)),q]) @ a
    return cv2.resize(displacement.reshape(135,240,2).astype(np.float32),
                      (1920,1080), interpolation=cv2.INTER_CUBIC)


class Eye:
    def __init__(self, base):
        cap = cv2.VideoCapture(base)
        cap.set(cv2.CAP_PROP_POS_FRAMES,792)
        ok, self.live = cap.read()
        cap.release()
        if not ok:
            raise ValueError('Missing live eye')
        self.shift = registration()
        y, x = np.indices(self.live.shape[:2], dtype=np.float32)
        self.xy = np.dstack((x,y))
        # A dry brush moves from the pupil, travelling along the lid before
        # filling the brow and face. The same bristles are used on every cel.
        rng = np.random.default_rng(520)
        dist = np.hypot(x-963, (y-550)*1.22)
        ridges = cv2.resize(rng.normal(size=(200, 12)).astype(np.float32),
                            (1920,1080), interpolation=cv2.INTER_CUBIC)
        ridges = cv2.remap(ridges,x,y+.58*(x-960),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        self.wave = dist + (24*ridges + 20*np.sin(y*.032+x*.015))*np.minimum(1,dist/350)
        self.lines = dist + .3*(y-550) + 40*np.sin(x*.019)

    def draw(self, cel, n):
        if n >= 20:
            return cel
        v = smooth((n+1)/9)
        photo = cv2.remap(self.live, self.xy + self.shift*np.float32(v), None,
                          cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        lut = np.rint(255*(np.arange(256)/255)**(1-.49*v)).astype(np.uint8)
        photo = cv2.LUT(photo, lut)
        grey = cv2.cvtColor(cel,cv2.COLOR_BGR2GRAY)
        black = smooth((62-grey.astype(np.float32))/42)
        trace = black * smooth((130*n+20-self.lines)/120)
        fill = smooth((87*(n-3)-self.wave)/165 + .5)
        a = np.maximum(trace, fill)
        a = cv2.cvtColor(np.rint(255*a).astype(np.uint8),cv2.COLOR_GRAY2BGR)
        return cv2.add(cv2.multiply(photo,cv2.bitwise_not(a),scale=1/255),
                       cv2.multiply(cel,a,scale=1/255))
