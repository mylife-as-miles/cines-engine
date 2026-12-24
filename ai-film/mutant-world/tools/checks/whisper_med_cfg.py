import sys, numpy as np
from faster_whisper import WhisperModel
a = np.load(sys.argv[1]).astype(np.float32); off = float(sys.argv[2])
m = WhisperModel('medium', device='cpu', compute_type='int8')
cfgs = {'vad': dict(vad_filter=True), 'beam1': dict(beam_size=1), 'no_words_beam5': dict(beam_size=5),
        'temp0_beam5_words': dict(beam_size=5, temperature=0.0)}
for k, c in cfgs.items():
    words = k != 'no_words_beam5'
    segs, _ = m.transcribe(a, language='ja', word_timestamps=words, condition_on_previous_text=False, **c)
    print('==', k)
    for s in segs:
        print(f'  seg {s.start + off:7.2f}-{s.end + off:7.2f} {s.text} (no_speech {s.no_speech_prob:.2f})')
        for w in (s.words or []):
            print(f'     {w.start + off:7.2f}-{w.end + off:7.2f} {w.word} p={w.probability:.2f}')
