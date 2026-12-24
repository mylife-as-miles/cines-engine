import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
root='/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/scratch/'
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2)
for f,w0 in (('02_04.wav','alleg'),('03_03.wav','alleg')):
    a,sr=sf.read(root+f); a=a.astype(np.float32)

    segs,_=m.transcribe(np.interp(np.arange(0,len(a),1.5),np.arange(len(a)),a).astype(np.float32),word_timestamps=True,language='en',beam_size=5)
    ws=[w for s in segs for w in s.words]
    print(f,[ (w.word.strip(),round(w.start,2),round(w.end,2)) for w in ws[:5]])
    # rms over time 10 ms, and high band (2.5-8k) fraction in 20ms windows across the first 2.5 s
    n=480; fr=[]
    for i in range(0,int(2.5*sr)-n,240):
        x=a[i:i+n]*np.hanning(n); X=np.abs(np.fft.rfft(x))**2; fq=np.fft.rfftfreq(n,1/sr)
        tot=X.sum()+1e-12; hi=X[(fq>2500)&(fq<8000)].sum()/tot
        fr.append((round(i/sr,2),round(10*np.log10(tot+1e-12),1),round(hi*100)))
    print(' t, dB, hi%:',[x for x in fr if x[1]>-25 or True][::2][:60])
