import sys; sys.path.insert(0,'/dev/shm/mw/lib'); import frames, cv2, numpy as np
f=frames.read(2200)[0]; cv2.imwrite('/dev/shm/mw/scan/sub_2200.png', cv2.cvtColor(f[900:1080,560:1360],cv2.COLOR_RGB2BGR))
f=frames.read(240)[0]; cv2.imwrite('/dev/shm/mw/scan/sub_240.png', cv2.cvtColor(f[900:1080,560:1360],cv2.COLOR_RGB2BGR))
print(frames.drawing_id(2201), frames.drawing_id(451), frames.drawing_id(452), frames.in_subtitle(2200))
