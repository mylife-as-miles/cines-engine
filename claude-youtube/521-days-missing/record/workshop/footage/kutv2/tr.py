import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=3)
for f in sys.argv[1:]:
    p=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
    s,_=m.transcribe(np.frombuffer(p,np.float32),beam_size=2,language='en',vad_filter=True)
    with open(f[:-4]+'.txt','w') as o:
        for x in s: o.write(f"{x.start:7.2f} {x.end:7.2f} {x.text}\n"); o.flush()
