import wave,numpy as np
from faster_whisper import WhisperModel
p='/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/scratch/v2/07_03.wav'
w=wave.open(p); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
if w.getnchannels()>1: x=x.reshape(-1,w.getnchannels()).mean(1)
n=int(len(x)/sr*16000); y=np.interp(np.arange(n)/16000,np.arange(len(x))/sr,x).astype(np.float32); pad=np.zeros(8000,np.float32)
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2)
s,_=m.transcribe(np.concatenate([pad,y,pad]),beam_size=5,language='en',word_timestamps=True,initial_prompt="That's where the other player's mother came in again. She got on a video call with the teenager while the FBI listened.")
print(' '.join(f"{q.word.strip()}@{q.start-.5:.2f}-{q.end-.5:.2f}" for g in s for q in g.words))
# loudness every 50 ms
h=int(sr*.05); print(' '.join(f"{i*.05:.2f}:{20*np.log10(np.sqrt((x[i*h:(i+1)*h]**2).mean())+1e-6):.0f}" for i in range(len(x)//h)))
