import subprocess, sys, json, numpy as np
from faster_whisper import WhisperModel
f,a,b,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
p=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",f,"-map","0:a:0","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout
x=np.frombuffer(p,np.float32); M=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=2)
s,_=M.transcribe(x,language="en",word_timestamps=True,beam_size=3,vad_filter=False)
o=open(out,"w")
for q in s:
    print(f"{q.start+a:7.2f}-{q.end+a:7.2f} {q.text.strip()}"); o.write(json.dumps([[w.word.strip(),round(w.start+a,2),round(w.end+a,2)] for w in q.words])+"\n")
