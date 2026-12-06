#!/usr/bin/env python3
"""Does the bed fight the narrator? T1 (the funk sting take) against T2 (the calm jazz bed) under audio/vo/vo.wav.

    /home/user/leonxlnx/earshot/.venv/bin/python tools/bed_test.py   -> audio/bed_test/{T1,T2}_under_vo.flac, audio/bed_test.json

Each bed is laid flat under the whole read (no ducking, no edit) with its loudness 15 LU under the voice's, which is
the level the mix will use, so the test hears what a viewer would. Per bed:
  - words: Whisper (large-v3-turbo) on the test mix, word errors against the script (it always drops "mm-hmm");
  - room for the voice: in the frames where the voice speaks, the voice-to-bed ratio in the 1-4 kHz band
    (consonants: where intelligibility lives), median and 10th percentile; and how often the bed's own attacks land
    in that band (onsets a second, 1-4 kHz spectral flux peaks);
  - mood: earshot's forced choice on the bed alone (calm and unhurried vs energetic and busy) and on the test mix in
    10 s windows (a calm narrator over gentle music vs a man talking over busy upbeat music vs a voice with no music).
"""
import json, os, sys
import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build_mix as bm          # noqa: E402  (the shared meter)
import vo                       # noqa: E402

SR = 48000
UNDER = 15.0
BEDS = {'T1': ('audio/score/T1.mp3', 5.0), 'T2': ('audio/score/T2.mp3', 0.0)}   # file, where the full band starts
OUT = os.path.join(ROOT, 'audio', 'bed_test')
MOOD = ('calm, relaxed, unhurried, gentle background music', ['energetic, upbeat, busy, punchy music'])
MIXQ = ('a calm man narrating quietly over soft, gentle background music',
        ['a man talking over loud, busy, upbeat funk music', 'a man talking with no music'])


def band(x, lo=1000, hi=4000):
    return signal.sosfiltfilt(signal.butter(4, [lo, hi], 'bandpass', fs=SR, output='sos'), x, axis=0)


def frames_db(x, win=0.02):
    n = int(win * SR); m = len(x) // n
    return 10 * np.log10(np.mean(x[:m * n].reshape(m, n) ** 2, axis=1) + 1e-12)


def main():
    from earshot import api
    os.makedirs(OUT, exist_ok=True)
    v = bm.load(os.path.join(ROOT, 'audio', 'vo', 'vo.wav'), 1)[:, 0]
    words = json.load(open(os.path.join(ROOT, 'audio', 'vo', 'words.json')))
    script = json.load(open(os.path.join(ROOT, 'design', 'brain_sample_script.json')))
    ref_words = [w for l in script['lines'] for w in vo.norm_words(l['text'])]
    lv = bm.lufs(v)
    speak = np.zeros(len(v) // int(0.02 * SR), bool)
    for w in words:
        speak[int(w['t0'] / 0.02):int(w['t1'] / 0.02)] = True
    vb = frames_db(band(v))
    rep = {'voice_lufs': round(lv, 2), 'bed_under_voice_lu': UNDER, 'beds': {}}
    for tid, (path, start) in BEDS.items():
        m = bm.load(os.path.join(ROOT, path), 2)[int(start * SR):]
        if len(m) < len(v):
            m = np.concatenate([m, m[:len(v) - len(m)]])
        m = m[:len(v)]
        m *= bm.undb(lv - UNDER - bm.lufs(m))
        mix = m + v[:, None]
        p = os.path.join(OUT, f'{tid}_under_vo.flac')
        sf.write(p, mix, SR, subtype='PCM_24')
        mb = frames_db(band(m.mean(axis=1)))
        k = min(len(mb), len(vb), len(speak))
        snr = (vb[:k] - mb[:k])[speak[:k]]
        # the bed's attacks in the consonant band
        bm16 = band(m.mean(axis=1))
        env = np.sqrt(np.convolve(bm16 ** 2, np.ones(480) / 480, 'same'))[::480]          # 10 ms
        flux = np.maximum(0, np.diff(20 * np.log10(env + 1e-9)))
        pk, _ = signal.find_peaks(flux, height=6.0, distance=5)
        r = vo.transcribe(vo.load(p, 16000))
        errs, ops = vo.word_errors(ref_words, vo.norm_words(r['text']))
        mood = api.match(os.path.join(ROOT, path), MOOD[0], alts=MOOD[1], start=start, end=start + 30)
        wins = []
        for t in range(0, int(len(v) / SR) - 9, 10):
            mt = api.match(p, MIXQ[0], alts=MIXQ[1], start=t, end=t + 10)
            wins.append({'t': t, 'p_calm': round(mt.get('p_vs_alts') or 0, 3),
                         'alts': [(a['query'][:30], round(a['p'], 3)) for a in mt.get('alts', [])]})
        rep['beds'][tid] = {
            'file': os.path.relpath(p, ROOT), 'source': path, 'from_s': start,
            'whisper_word_errors': errs, 'whisper_ops': ops, 'heard': r['text'].strip(),
            'voice_over_bed_1_4k_db': {'median': round(float(np.median(snr)), 1), 'p10': round(float(np.percentile(snr, 10)), 1)},
            'bed_attacks_1_4k_per_s': round(len(pk) / (len(v) / SR), 2),
            'bed_alone_calm_vs_energetic': round(mood.get('p_vs_alts') or 0, 3),
            'mix_windows_calm_narrator': wins,
            'mix_calm_narrator_mean': round(float(np.mean([w['p_calm'] for w in wins])), 3)}
        print(tid, json.dumps({k: v_ for k, v_ in rep['beds'][tid].items() if k not in ('heard', 'mix_windows_calm_narrator')}), flush=True)
        for w in wins:
            print('   ', w)
    a, b = rep['beds']['T1'], rep['beds']['T2']
    rep['verdict'] = ('T1 fights the voice' if (a['mix_calm_narrator_mean'] < 0.5 or a['bed_alone_calm_vs_energetic'] < 0.5
                                                or a['voice_over_bed_1_4k_db']['p10'] < b['voice_over_bed_1_4k_db']['p10'] - 3)
                      else 'T1 sits under the voice')
    json.dump(rep, open(os.path.join(ROOT, 'audio', 'bed_test.json'), 'w'), indent=1)
    print(rep['verdict'])


if __name__ == '__main__':
    main()
