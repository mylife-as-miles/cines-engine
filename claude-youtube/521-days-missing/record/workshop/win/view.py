import sys, numpy as np, cv2, glob, os
d, out = sys.argv[1], sys.argv[2]; ids = [int(x) for x in sys.argv[3].split(',')]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 448
def lay(room, S, n, D, T=2.6, R=3.4):      # the room behind the front, seen straight on
    h = room.shape[0]; k = T / R * h; a = (h - k) / 2; M = np.array([[k / n, 0, a], [0, k / n, a]], np.float32)
    return cv2.warpAffine(room, M, (n, n), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
tm = lambda a: (np.clip(a / (1 + .6 * a), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
rows = []
for i in ids:
    s = np.load(f"{d}/w{i:02d}_snow.npz"); q = np.load(f"{d}/w{i:02d}_dry.npz") if os.path.exists(f"{d}/w{i:02d}_dry.npz") else None
    f, m, r = [s[k].astype(np.float32) for k in ("front", "mid", "room")]; n = f.shape[0]; w, h = s["size"]
    r = lay(r[..., :3], 0, n, 1.3); warm = f[..., :3] + (1 - f[..., 3:]) * (m[..., :3] + (1 - m[..., 3:]) * r)
    y = int(n / 2 - h / 2.6 * n / 2); x = int(n / 2 - w / 2.6 * n / 2); op = warm[y:n - y, x:n - x] @ [.2126, .7152, .0722]
    k = .5 / op.mean(); A = tm(warm * k + s["night"].astype(np.float32)[..., None] * np.array([.10, .17, .36]) * .30); im = [A]
    print(i, "opening mean %.3f p50 %.3f p99 %.2f  wall %.4f  night %.3f" % (op.mean(), np.median(op), np.percentile(op, 99), warm[:, :n // 12].mean(), s["night"].mean()), "size", n)
    if q is not None:
        big = lambda a: cv2.resize(a.astype(np.float32), (n, n)); rp = lay(big(q["roomp"]), 0, n, 1.3); mp = big(q["midp"]); c = (1 - f[..., 3]) * (mp + (1 - m[..., 3]) * rp)
        cm = c[y:n - y, x:n - x].mean(); print("   phone mean %.4f" % cm); im.append(tm(c[..., None] / cm * .35 * np.array([.62, .82, 1.15]) + q["night"].astype(np.float32)[..., None] * np.array([.10, .17, .36]) * .30))
    rows.append(np.hstack([cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA) for a in im]))
c = int(sys.argv[5]) if len(sys.argv) > 5 else 2
while len(rows) % c: rows.append(rows[0] * 0)
cv2.imwrite(out, np.vstack([np.hstack(rows[i:i + c]) for i in range(0, len(rows), c)])[..., ::-1])
