import subprocess,numpy as np,sys
from PIL import Image,ImageDraw
SR=16000
for n in ('one','two'):
    f=f'/home/user/cines-engine/claude-youtube/521-days-missing/audio/score/v2_{n}.flac'
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    N=4096; hop=len(x)//1600
    fr=np.stack([x[i:i+N]*np.hanning(N) for i in range(0,len(x)-N,hop)])
    X=20*np.log10(np.abs(np.fft.rfft(fr,axis=1))+1e-6)
    fq=np.fft.rfftfreq(N,1/SR); ys=np.geomspace(40,6000,420); 
    im=np.stack([X[:,int(np.argmin(abs(fq-y)))] for y in ys[::-1]])
    im=np.clip((im-im.max()+70)/70,0,1)
    rms=[20*np.log10(np.sqrt((x[i:i+SR*8]**2).mean())+1e-9) for i in range(0,len(x),SR*8)]
    print(n,'level per 8 s:',' '.join(f'{r:.0f}' for r in rms))
    Image.fromarray((im*255).astype('uint8')).save(f'{sys.argv[1]}/score_{n}.png')
