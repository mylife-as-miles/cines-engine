import sys; sys.path.insert(0,'/dev/shm/mw/lib'); import frames, subs, cv2, numpy as np
for i in (240, 660, 2200):
    f=frames.read(i)[0]; dark=(f*0.35).astype(np.uint8); out=subs.protect(i,f,dark)
    cv2.imwrite(f'/dev/shm/mw/scan/subtest_{i}.png', cv2.cvtColor(out[880:1030,360:1560],cv2.COLOR_RGB2BGR))
print(frames.drawing_id(452), frames.drawing_id(453))
