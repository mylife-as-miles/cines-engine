import numpy as np, cv2
f = np.load('/dev/shm/mw/fix_catch/m2722.npy')
F = f.astype(np.int16)
H, W = f.shape[:2]

def near(c, t=10):
    return np.abs(F - np.array(c, np.int16)).max(2) <= t

BASE, SHAD, HIL = (208, 134, 98), (164, 89, 71), (232, 160, 121)
SM1, SM2, SM3 = (245, 219, 196), (231, 202, 182), (178, 128, 113)
fill = (near(BASE) | near(SHAD) | near(HIL)).astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W]
box = (yy < 700) & (xx > 280) & (xx < 1260)
n, lab, st, _ = cv2.connectedComponentsWithStats(fill & box.astype(np.uint8), 8)
FILL = np.zeros_like(fill)
for k in range(1, n):
    if st[k, 4] > 150:
        FILL[lab == k] = 1
smear = (near(SM1, 12) | near(SM2, 12) | near(SM3, 12)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(smear, 8)
SMEAR = np.zeros_like(smear)
for k in range(1, n):
    if st[k, 4] > 2000:
        SMEAR[lab == k] = 1
SMEAR = cv2.morphologyEx(SMEAR, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))

def fill_holes(m):
    m = m.astype(np.uint8)
    inv = 1 - m
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, 4)
    out = m.copy()
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if x > 0 and y > 0 and x + w < m.shape[1] and y + h < m.shape[0] and a < 20000:
            out[lab == k] = 1
    return out

P = fill_holes(cv2.morphologyEx(FILL, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))))
lum = f.mean(2)
dark = ((lum < 125) & (F[..., 0] >= F[..., 2] - 10)).astype(np.uint8)
R = cv2.dilate(P, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) & dark & (1 - SMEAR)
Q = fill_holes(P | R)
np.savez_compressed('/dev/shm/mw/fix_catch/masks_dev.npz', FILL=FILL, SMEAR=SMEAR, P=P, R=R, Q=Q)
vis = f.copy() // 3
vis[Q == 1] = (255, 200, 0)
vis[P == 1] = (255, 140, 0)
vis[R == 1] = (255, 0, 0)
vis[SMEAR == 1] = (240, 240, 240)
cv2.imwrite('/dev/shm/mw/fix_catch/masks_dev.png', vis[0:760, 250:1350][..., ::-1])
