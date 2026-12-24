import sys,cv2,numpy as np
k,I,dst=sys.argv[1],[int(x) for x in sys.argv[2].split(',')],sys.argv[3]
c=cv2.VideoCapture(f'out/gfx3/{k}.mp4'); F=[]
while 1:
    o,f=c.read()
    if not o: break
    F.append(f)
W=np.array([.0722,.7152,.2126]); Y=[(f[::2,::2]@W) for f in F]
print(len(F),F[0].shape,'mean by 6 frames',[round(float(np.mean([y.mean() for y in Y[i:i+6]])),1) for i in range(0,len(F),6)]); print('p99',[int(np.percentile(y,99)) for y in Y[::6]]); print('p5',[round(float(np.percentile(y,5)),1) for y in Y[::6]])
d=[float(np.abs(Y[i+1]-Y[i]).mean()) for i in range(len(Y)-1)]; print('change min %.2f at %d, max %.2f at %d'%(min(d),int(np.argmin(d)),max(d),int(np.argmax(d))))
s=lambda i: cv2.resize(F[i],(960,540),interpolation=cv2.INTER_AREA); cv2.imwrite(dst,np.vstack([np.hstack([s(a),s(b)]) for a,b in zip(I[::2],I[1::2])]))
