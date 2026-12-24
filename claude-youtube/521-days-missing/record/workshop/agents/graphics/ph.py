import sys, hashlib; sys.path.insert(0, "gfx3"); import cv2, numpy as np, shots_lines as L
r = L.ROOMS[1]; f = L.STAGES / r["file"]; W, H = 1920, 1080
q = L.cached(f"room_{r['name'].replace(' ', '_')}_{hashlib.md5(f.read_bytes() + repr((r['outline'], r.get('level'))).encode()).hexdigest()[:10]}", lambda: L.cut(r))
im = cv2.imread(str(f)); up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR); hole = up(cv2.GaussianBlur(q[..., 6], (0, 0), 1.2)).astype(np.float32)[..., None] / 255
pic = L.undo(im[..., ::-1]) * .93; bare = L.undo(up(q[..., :3])[..., ::-1]) * .93; clean = pic * (1 - hole) + bare * hole; u = (.16, .86)
crop = lambda a: cv2.resize(a[:, int(u[0] * W):int(u[1] * W)], (672, 540), interpolation=cv2.INTER_AREA)
B = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
show = lambda a: (np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1]
a, b = crop(pic), crop(clean)
cv2.imwrite(sys.argv[1], np.vstack([np.hstack([show(a), show(B(a, 4.4))]), np.hstack([show(b), show(B(b, 4.4))])]), [1, 90])
