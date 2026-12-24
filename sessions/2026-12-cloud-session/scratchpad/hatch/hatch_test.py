import sys, numpy as np, cv2
sys.path.insert(0, '/home/user/cines-engine/ai-film/sisyphus/tools')
S = '/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad'
INK, PAPER = 17.0, 255.0
H, W = 1080, 1920
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def noise(seed, scale, amp):
    r = np.random.default_rng(seed)
    n = r.standard_normal((H // scale + 2, W // scale + 2)).astype(np.float32)
    return cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC) * amp

def hatch_layer(angle, spacing, seed, width=1.1):
    a = np.deg2rad(angle)
    u = xx * np.cos(a) + yy * np.sin(a)          # across the strokes
    u = u + noise(seed, 90, 1.6) + noise(seed + 1, 12, 0.35)   # hand wobble
    d = np.abs(((u / spacing) % 1.0) - 0.5) * spacing          # distance to the nearest stroke centre
    line = np.clip(1.0 - (d - (0.5 * spacing - width)) / 0.9, 0, 1)  # placeholder
    line = np.clip((width - np.abs(d - 0.5 * spacing)) / 0.9 + 0.5, 0, 1)
    # broken pencil: strokes fade in and out along their length
    brk = np.clip(noise(seed + 2, 40, 1.0) + 0.9, 0, 1)
    return line * brk

def hatch(rgb, n, level=150, soft=40, tone_hi=246, tone_lo=196):
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    t = np.clip((g - (level - soft / 2)) / soft, 0, 1); t = t * t * (3 - 2 * t)
    bw = INK + (PAPER - INK) * t
    shade = cv2.GaussianBlur(g, (0, 0), 3.0)
    shade = np.clip((tone_hi - shade) / (tone_hi - tone_lo), 0, 1)
    seed = 1974 + (n // 2) * 7
    l1 = hatch_layer(38, 8.0, seed) * np.clip((shade - 0.12) / 0.15, 0, 1)
    l2 = hatch_layer(-52, 9.0, seed + 11) * np.clip((shade - 0.45) / 0.15, 0, 1)
    l3 = hatch_layer(38, 8.0, seed + 23) * np.clip((shade - 0.75) / 0.12, 0, 1)
    pencil = np.maximum(np.maximum(l1, l2), l3) * 0.78        # graphite, not full black
    out = bw - (bw - INK) * pencil
    return np.repeat(out[..., None], 3, axis=2).clip(0, 255).astype(np.uint8)

for f in [320, 480]:
    rgb = cv2.cvtColor(cv2.imread(f'{S}/cel/or_{f}.png'), cv2.COLOR_BGR2RGB)
    out = hatch(rgb, f)
    cv2.imwrite(f'{S}/hatch/h_{f}.png', cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
    cv2.imwrite(f'{S}/hatch/h_{f}_crop.png', cv2.cvtColor(out[200:800, 900:1600], cv2.COLOR_RGB2BGR))
print('ok')
