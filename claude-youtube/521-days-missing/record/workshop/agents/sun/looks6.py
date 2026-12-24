import sys, math
sys.path.insert(0, "$WORK/agents/sun")
import sky_np
P = "$WORK/agents/sun/L/"
S1, S2 = np.load(P + "r1_skies.npz"), np.load(P + "k2_skies.npz")
T = lambda x, y, e: (x / math.hypot(x, y) * math.cos(math.radians(e)), y / math.hypot(x, y) * math.cos(math.radians(e)), math.sin(math.radians(e)))
SUN = T(-0.92, -0.39, 11.5)
def streak(name):
    a, b = S2[name].astype(np.float32), S2["base"].astype(np.float32)
    near = sky_np.base(dict(ramp=[(0, (0, 0, 0)), (1, (0, 0, 0))], sun=T(-.88, -.47, 10.5), low=((0, 0, 0), 1, 0, 0)), 480, 270)[1]
    rgb = np.array((1.30, 1.16, 1.02)) * (1 - near) + np.array((1.60, 1.30, 0.98)) * near
    f = ((a - b) / (rgb - b))[..., 0:1]                # the red channel has the widest gap
    return np.clip(f, 0, 1).astype(np.float32)
seen0 = None
old_ramp = dict(ramp=[(0, (1.010, 0.900, 0.725)), (0.02, (0.805, 0.795, 0.735)), (0.06, (0.460, 0.565, 0.665)), (0.12, (0.213, 0.340, 0.523)), (0.20, (0.106, 0.198, 0.385)), (0.32, (0.058, 0.117, 0.265)), (0.6, (0.032, 0.069, 0.173)), (0.9, (0.023, 0.051, 0.127))], sun=SUN, low=((1.670, 1.210, 0.715), 0.036, 0.42, 0.50))
K["seen"] = None
def sky_look(name, spec, st="s05", k=1.0, crgb=(1.5, 1.33, 1.17), sun=1.0, dome=(1, 1, 1), lamps=0.5):
    b, near, up = sky_np.base(dict(spec, sun=SUN), 480, 270)
    f = streak(st) * k if st else 0
    new = (b * (1 - f) + np.array(crgb) * f).astype(np.float32)
    a = A[..., None]
    land = L["sun"] * np.asarray(sun, np.float32) + L["lamps"] * lamps
    # the sky group's land part: what is left when the old visible sky is taken off outside the outline
    lin = land + L["sky"] * a * np.asarray(dome, np.float32) + new * (1 - a)
    # edge pixels: L["sky"]*a counts the sky share twice at the outline; small at this size
    B = ((4, .03), (16, .02), (70, .015))
    lin = lin + LL.bloom(lin, B) - lin * sum(w for _, w in B)
    d = LL.view(lin, 0.0)
    p = f"{out}/{name}.png"
    LL.write_png(p, d)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", GRADE, p.replace(".png", "_g.png")], check=True)
    os.unlink(p)
