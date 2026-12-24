from run2 import *
import finish_lut as F, tone
def clip(name, png, t, wd=800):
    a = cv2.cvtColor(cv2.imread(png), cv2.COLOR_BGR2RGB); g = tone.apply(a, t, 0.5, 1.) if t else a
    b = (F.lift(g.reshape(-1, 3) / 255.).reshape(g.shape)[..., ::-1] * 255 + .5).clip(0, 255).astype(np.uint8); print(name, pv.num(b), flush=True); return pv.lab(b, wd, name)
if __name__ == "__main__":
    now = pv.TON["v2-09-01"]; new = {"ev": -0.5, "out": -0.9, "pools": [{"xy": [0.5, 0.5], "r": [0.36, 0.44], "soft": 1.4}], "sat": 0.58, "keep": 1.0, "tint": [0.80, 0.97, 1.33], "gamma": 1.08}
    pv.sheet(O + "Q.jpg", [clip("09-01 now", O + "q0.png", now), clip("new", O + "q0.png", new), clip("09-01 end now", O + "q1.png", now), clip("new", O + "q1.png", new)], 2)
