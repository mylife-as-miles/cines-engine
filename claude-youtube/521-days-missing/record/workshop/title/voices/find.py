import sys, os, json, subprocess, numpy as np
S="$WORK"



from faster_whisper import WhisperModel
M=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=2)
out={}
for name,a,b in (("hook",68.5,76.0),("end",94.0,108.5),("alive",187.5,197.5)):
    p=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",S+"/footage/in2/e.mp4","-map","0:a:0","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout
    x=np.frombuffer(p,np.float32)
    seg,_=M.transcribe(x,language="en",word_timestamps=True,beam_size=5,vad_filter=False,condition_on_previous_text=False)
    W=[(round(w.start+a,2),round(w.end+a,2),w.word.strip()) for s in seg for w in s.words]; out[name]=W
    print(name," ".join(f"{w[2]}[{w[0]:.2f}-{w[1]:.2f}]" for w in W))
json.dump(out,open(S+"/title/voices/found.json","w"))
