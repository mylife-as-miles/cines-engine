"""Word times for each V2 line: faster-whisper small.en with word timestamps (analysis only)."""
import json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
lines = json.load(open(sys.argv[1], encoding='utf-8'))
adir, out = sys.argv[2], sys.argv[3]
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
res = {}
for l in lines:
    lid = f"{l['chapter']}.{l['index']:02d}"
    pcm = subprocess.run(['ffmpeg','-v','error','-i',os.path.join(adir,l['file']),'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
    segs, _ = m.transcribe(np.frombuffer(pcm, np.float32), word_timestamps=True, beam_size=1, language='en', vad_filter=False)
    ws = [(w.word.strip(), round(w.start, 3), round(w.end, 3)) for s in segs for w in s.words]
    res[lid] = {"dur": l['duration'], "words": ws}
    print(lid, len(ws), flush=True)
json.dump(res, open(out, 'w'), indent=0)
