"""Does a listener understand every line of the finished mix? Word error of each line, as heard by the recogniser, against its text."""
import sys, json, re, subprocess, difflib, numpy as np
from faster_whisper import WhisperModel
R='/home/user/cines-engine/claude-youtube/521-days-missing/'
e=json.load(open(R+'design/edit/EDL_v2.json')); V=[v for v in e['voice'] if v.get('text')]
want=set(sys.argv[1].split(',')) if len(sys.argv)>1 else {v['id'] for v in V}
p=subprocess.run(['ffmpeg','-v','error','-i',R+'out/audio/mix_v2.m4a','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout; x=np.frombuffer(p,np.float32)
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2)
norm=lambda t: re.sub(r"[^a-z0-9' ]",' ',t.lower().replace('-',' ')).split()
for v in V:
    if v['id'] not in want: continue
    a=x[int((v['start']-.15)*16000):int((v['start']+v['speech']+.25)*16000)]; a=np.concatenate([np.zeros(4800,np.float32),a,np.zeros(8000,np.float32)])
    segs,_=m.transcribe(a,beam_size=5,language='en',vad_filter=False,condition_on_previous_text=False,word_timestamps=True); W=[w for s in segs for w in s.words]
    h,t=norm(' '.join(w.word for w in W)),norm(v['text']); d=[(' '.join(t[i:j]),' '.join(h[k:l])) for op,i,j,k,l in difflib.SequenceMatcher(None,t,h).get_opcodes() if op!='equal']
    print(f"{v['id']:7s} {len(t):3d} words, {'all heard' if not d else 'differences (text -> heard): '+str(d)}; surest/least sure word {max(w.probability for w in W):.2f}/{min(w.probability for w in W):.2f}",flush=True)
