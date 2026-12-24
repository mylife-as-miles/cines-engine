import numpy as np
d = np.load("hand.npz"); H = d["head"]; J = d["J"]; seg = list(d["seg"])
for z in np.arange(1.50, 1.62, 0.01):
    s = H[np.abs(H[:, 2] - z) < .005]
    row = []
    for y in np.arange(-0.10, 0.06, 0.02):
        q = s[np.abs(s[:, 1] - y) < .010]; row.append("%6.1f" % (1000 * q[:, 0].min()) if len(q) else "   .  ")
    print("z %.2f" % z, "x of the right side at y -100..40 mm:", " ".join(row))
hair = d["hair"]
print("hair near", hair.shape)
for z in np.arange(1.40, 1.64, 0.02):
    s = hair[np.abs(hair[:, 2] - z) < .01]; row = []
    for y in np.arange(-0.12, 0.12, 0.02):
        q = s[np.abs(s[:, 1] - y) < .010]; row.append("%6.1f" % (1000 * np.percentile(q[:, 0], .2)) if len(q) > 50 else "   .  ")
    print("hair z %.2f" % z, "outermost x at y -120..100:", " ".join(row))
c = d["cuff"]; print("cuff", c.shape, c.min(0), c.max(0))
print("elbow", d["elbow"], "wrist", J[0]); print("phone", d["phone"].round(3).tolist())
for s, j in zip(seg, J): print(s, j.round(4))
