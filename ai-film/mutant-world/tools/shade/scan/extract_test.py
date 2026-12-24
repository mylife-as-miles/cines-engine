import sys; sys.path.insert(0,'/dev/shm/mw/lib'); import frames, cv2
T=[100,240,322,500,613,660,1000,1180,1500,1850,1913,2200,2254,2318,2431,2465,2515,2560,2716,2746,2800,2954,3013,3127,3146,3200]
for i in T:
    f=frames.read(i)[0]; cv2.imwrite(f'/dev/shm/mw/test/f_{i:04d}.png', cv2.cvtColor(f,cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION,1])
open('/dev/shm/mw/test/LIST.txt','w').write(' '.join(map(str,T))+'\n')
print(len(T))
