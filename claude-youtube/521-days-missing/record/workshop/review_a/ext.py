import cv2,json,sys,time
out=sys.argv[1]; lo=int(sys.argv[2]); hi=int(sys.argv[3])
fr=[f for f in json.load(open(out+'/frames.json')) if lo<=f<hi]
c=cv2.VideoCapture('out/preview/now/521_chapters_1_2.mp4')
print(c.get(cv2.CAP_PROP_FRAME_COUNT))
c.set(cv2.CAP_PROP_POS_FRAMES,lo)
i=lo; t=time.time(); want=set(fr); n=0
while i<hi:
    ok=c.grab()
    if not ok: print('end at',i); break
    if i in want:
        ok,f=c.retrieve(); cv2.imwrite(f'{out}/full/{i:05d}.jpg',f,[cv2.IMWRITE_JPEG_QUALITY,95]); n+=1
    i+=1
    if time.time()-t>105: print('time, stopped at',i); break
print('wrote',n,'at',i,'%.1fs'%(time.time()-t))
