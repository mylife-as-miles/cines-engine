D="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/"
import os
f="house_exterior_set.py"; s=open(D+f).read()
a=s.index("def _below_word("); b=s.index("def _pool_view(")
s=s[:a]+'''def _below_word(x, y, k, height, pad=0.05):
    """Clump scales k limited so that nothing between the wide lens and the place of its word rises above the foot of
    the letters (the grass gets shorter toward them), nor between the west lamp and them, so no blade shades a letter's
    face; in every plate, with the word or without."""
    text, size, (cx, cy), yaw = WORD_ARTICLES
    half = word.layout(text)[1] * size / 2
    a = math.radians(yaw)
    ends = [(cx + s * half * math.cos(a), cy + s * half * math.sin(a)) for s in (-1.0, 1.0)]
    x, y = np.asarray(x, float), np.asarray(y, float)
    for (ex, ey, ez), (ax, ay) in ((WIDE_EYE, WIDE_AIM[:2]), ((WEST_LAMP[0], WEST_LAMP[1] + 2.68, 7.1), (cx, cy))):
        n = math.hypot(ax - ex, ay - ey)
        fx, fy = (ax - ex) / n, (ay - ey) / n

        def seen(px, py):
            return (px - ex) * fx + (py - ey) * fy, (px - ex) * fy - (py - ey) * fx
        (d0, t0), (d1, t1) = sorted((seen(*e) for e in ends), key=lambda e: e[1] / e[0])
        d, t = seen(x, y)
        u = t / np.maximum(d, 0.05)
        # the depth of the word's line along each ray t = u d
        m = (d1 - d0) / (t1 - t0)
        dw = (d0 - m * t0) / np.maximum(1.0 - m * u, 1e-3)
        inside = (d > 0.0) & (u > t0 / d0 - pad) & (u < t1 / d1 + pad) & (d < dw + 0.12)
        room = np.maximum(ez * (1.0 - d / dw) + 0.015, 0.0) / (height * 1.47)
        k = np.where(inside, np.minimum(k, room), k)
    return k


'''+s[b:]
compile(s,f,"exec"); open(D+f+".tmp","w").write(s); os.replace(D+f+".tmp",D+f)
