import sys, numpy as np
from faster_whisper import WhisperModel
a = np.load(sys.argv[1]).astype(np.float32)
off = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
for name in ['small', 'medium']:
    m = WhisperModel(name, device='cpu', compute_type='int8')
    for vad in (False,):
        segs, info = m.transcribe(a, language='ja', vad_filter=vad, word_timestamps=True, beam_size=5,
                                  condition_on_previous_text=False)
        print(f'== {name}')
        for s in segs:
            print(f'  seg {s.start + off:7.2f}-{s.end + off:7.2f} {s.text}  (no_speech {s.no_speech_prob:.2f}, logprob {s.avg_logprob:.2f})')
            for w in s.words or []:
                print(f'     {w.start + off:7.2f}-{w.end + off:7.2f} {w.word} p={w.probability:.2f}')
