import sys; sys.path[:0]=['gfx3']; import numpy as np, cv2, shots_monitor as M; from gl import GL,finish
g=GL(480,270); shot=M.make('v2-06-01p',g,134/24); F=[]
for n in [0,2,4,8,12]+list(range(79,89))+list(range(98,108)): r=shot(n/24,4); a=finish(r['hdr'],n,**r['finish'])[...,::-1][:, 130:350].copy(); cv2.putText(a,f'{n} {n/24:.2f}',(4,14),0,.42,(255,255,255),1,cv2.LINE_AA); F.append(a)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(F[i:i+5]) for i in range(0,25,5)]))
