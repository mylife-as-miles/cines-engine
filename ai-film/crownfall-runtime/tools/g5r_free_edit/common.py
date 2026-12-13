import numpy as np, subprocess
from PIL import Image
from scipy.ndimage import gaussian_filter, grey_dilation
W,H=1470,630
def read_video(path):
    p=subprocess.run(['ffmpeg','-v','error','-i',path,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True)
    v=np.frombuffer(p.stdout,np.uint8)
    return v.reshape(-1,H,W,3)
def smooth(x,a,b):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def matte(F,plate,lo=10,hi=30):
    dif=np.abs(F.astype(np.float32)-plate).max(2)
    dif=gaussian_filter(dif,1.5)
    A=smooth(dif,lo,hi)
    A=grey_dilation(A,size=(5,5))
    return gaussian_filter(A,2)
