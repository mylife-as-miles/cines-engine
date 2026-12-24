import sys, cv2, numpy as np
sys.path.insert(0, '/dev/shm/mw/look_c')
import shade
cols = np.array([[60, 60, 60], [230, 40, 40], [240, 200, 150], [150, 90, 50], [40, 60, 200], [160, 40, 220], [255, 255, 255]], np.uint8)
tiles = []
for f in map(int, sys.argv[1:]):
    rgb = cv2.imread(f'/dev/shm/mw/test/f_{f:04d}.png')[..., ::-1].copy()
    hr = cv2.resize(rgb, (960, 540), interpolation=cv2.INTER_AREA)
    sm = cv2.bilateralFilter(cv2.bilateralFilter(hr, 5, 24, 3), 5, 24, 3)
    lab_s = cv2.cvtColor(sm.astype(np.float32) / 255, cv2.COLOR_RGB2Lab)
    mat = shade.materials(lab_s)
    vis = (hr.astype(np.float32) * 0.35 + cols[mat].astype(np.float32) * 0.65).astype(np.uint8)
    vis = cv2.resize(vis, (480, 270))
    cv2.putText(vis, str(f), (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    tiles.append(vis[..., ::-1])
while len(tiles) % 4:
    tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite('/dev/shm/mw/look_c/matviz.jpg', np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
