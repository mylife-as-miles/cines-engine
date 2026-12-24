import sys, numpy as np
from faster_whisper import WhisperModel
a = np.load(sys.argv[1]).astype(np.float32)          # 16 kHz, A2 0-5 s
SR = 16000
clips = [(0.5, 5.0), (0.85, 5.0), (0.95, 5.0), (1.05, 5.0), (1.2, 5.0), (0.0, 2.30), (0.0, 2.42), (0.0, 2.52), (0.0, 2.70)]
for name in ['small', 'medium']:
    m = WhisperModel(name, device='cpu', compute_type='int8')
    print('==', name)
    for t0, t1 in clips:
        seg = a[int(t0*SR):int(t1*SR)]
        seg = np.concatenate([np.zeros(int(0.3*SR), np.float32), seg, np.zeros(int(0.3*SR), np.float32)])
        segs, _ = m.transcribe(seg, language='ja', vad_filter=False, word_timestamps=True, beam_size=5,
                               condition_on_previous_text=False)
        words = [(w.start - 0.3 + t0, w.end - 0.3 + t0, w.word) for s in segs for w in (s.words or [])]
        print(f'  clip {t0:.2f}-{t1:.2f}: ' + ' '.join(f'{w}[{s:.2f}-{e:.2f}]' for s, e, w in words))
