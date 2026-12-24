"""python look2.py OUT.jpg FILE@a-b@fmax@nwin ...  -> stacked spectrograms, one scale (-95..-30 dB)"""
import sys; sys.path.insert(0,sys.path[0])
from spec import *
ims=[]
for a in sys.argv[2:]:
    f,r,fm,nw=a.split('@'); t0,t1=map(float,r.split('-')); x=load(f); t1=min(t1,len(x)/FS)
    spec(x,t0,t1,f'{W}/e_.jpg',fmax=int(fm),nwin=int(nw),width=1500,H=330,lo=-95,hi=-30,tick=.1 if t1-t0<3 else .25); im=cv2.imread(f'{W}/e_.jpg'); cv2.putText(im,a.split('/')[-1],(560,20),cv2.FONT_HERSHEY_SIMPLEX,.6,(255,255,255),2,cv2.LINE_AA); ims.append(im)
os.remove(f'{W}/e_.jpg'); cv2.imwrite(sys.argv[1],np.vstack(ims),[cv2.IMWRITE_JPEG_QUALITY,86])
