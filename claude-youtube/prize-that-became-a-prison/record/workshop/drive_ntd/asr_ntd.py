import wave, numpy as np, json, re, sys
from faster_whisper import WhisperModel
m=WhisperModel("Systran/faster-whisper-small.en", device="cpu", compute_type="int8", cpu_threads=3)
w=wave.open("ntd.wav"); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
segs,_=m.transcribe(a, vad_filter=True, word_timestamps=True, beam_size=5)
fix=lambda t: re.sub(r"\bDon\b","Dawn",t)
out=[]
for s in segs:
    out.append({"start":round(s.start,2),"end":round(s.end,2),"text":fix(s.text.strip()),"words":[{"w":fix(x.word.strip()),"s":round(x.start,2),"e":round(x.end,2)} for x in s.words]})
json.dump(out,open("ntd_asr.json","w"),indent=1)
with open("ntd_transcript.txt","w") as f:
    for s in out: f.write(f"[{int(s['start']//60)}:{s['start']%60:05.2f}] {s['text']}\n")
print(len(out),"segments")
