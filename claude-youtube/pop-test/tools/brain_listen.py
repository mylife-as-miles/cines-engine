#!/usr/bin/env python3
"""Hear the Brain Dose mixes the way a viewer would: the words, the gags, the cuts.

    /home/user/leonxlnx/earshot/.venv/bin/python tools/brain_listen.py [--video out/brain_sample_bright.mp4]
        -> audio/brain_listen.json

- words: Whisper (large-v3-turbo, local) on audio/brain_mix.wav against the script (it always drops "mm-hmm" and
  may add "thank you" over a silent tail: both are its own habits, checked against the stems);
- gags: each effect in the mix, a forced choice between "<what is around it> and <the effect>", the same alone, and
  the same with a drum hit (earshot), in a window from just before the event; what is around it is read from the
  stems (the narrator, the bed, or the room);
- Dex's murmur alone: 'mm-hmm' against a word, a hum, a boop, a cough;
- cuts: earshot's timeline of the sample mix against the video (sound events near the picture's cuts).
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import vo                       # noqa: E402
import build_mix as bm          # noqa: E402

A = lambda *p: os.path.join(ROOT, *p)
WHAT = {'cutlery': 'cutlery clinking on plates', 'fade_1': 'a soft downward whoosh', 'fade_2': 'a soft downward whoosh',
        'fade_3': 'a soft downward whoosh', 'murmur': "a person murmuring 'mm-hmm' with the mouth closed",
        'whoosh': 'a quick whoosh', 'clink_1': 'a fork tapping a plate', 'clink_2': 'a fork tapping a plate',
        'clink_3': 'a fork hitting a plate', 'crunch': 'someone crunching food', 'yip': 'a small dog yapping',
        'chair': 'a wooden chair creaking', 'boop': 'a soft cartoon boop', 'bowl_drop': 'something dropped into a bowl with a soft thud',
        'suck': 'a quick inward suck of air', 'big_pop': 'a big cartoon pop', 'head_turn': 'a fast swish',
        'slide': 'a plate slid across a table', 'phone': 'a mobile phone vibrating on a table', 'murmur_r3': "a person murmuring 'mm-hmm' with the mouth closed"}


def context(stems, t):
    i0, i1 = int(max(0, t - 0.3) * bm.SR), int((t + 0.3) * bm.SR)
    lv = {k: bm.loud_max(v[i0:i1], 0.1) if i1 > i0 else -99 for k, v in stems.items()}
    if lv.get('vo', -99) > lv.get('music', -99) - 6 and lv.get('vo', -99) > -40: return 'a man talking calmly'
    if lv.get('music', -99) > -40: return 'soft jazz piano and bass'
    return 'a quiet room'


def main():
    from earshot import api
    a = sys.argv[1:]
    video = A(a[a.index('--video') + 1]) if '--video' in a else A('out', 'brain_sample_bright.mp4')
    rep = json.load(open(A('audio', 'brain_mix_report.json')))
    script = json.load(open(A('design', 'brain_sample_script.json')))
    res = {}
    r = vo.transcribe(vo.load(A('audio', 'brain_mix.wav'), 16000))
    ref = [w for l in script['lines'] for w in vo.norm_words(l['text'])]
    errs, ops = vo.word_errors(ref, vo.norm_words(r['text']))
    res['whisper'] = {'word_errors': errs, 'ops': ops, 'heard': r['text'].strip()}
    print('whisper:', errs, ops)
    vo._ASR.clear()
    for kind, mixf, pre in (('sample', 'brain_mix.wav', 'brain'), ('short', 'short_mix.wav', 'short')):
        stems = {k: bm.load(A('audio', 'stems', f'{pre}_{k}.flac')) for k in ('vo', 'music', 'fx')}
        mix = A('audio', mixf); out = []; seen = set()
        for c in rep[kind]['cues']:
            key = (c['sound'], round(c['t'], 2))
            if c['sound'] not in WHAT or key in seen: continue
            seen.add(key); what = WHAT[c['sound']]; ctx = context(stems, c['t'])
            s0 = max(0.0, c['start'] - 0.05); s1 = min(rep[kind]['duration_s'], max(c['t'] + 0.45, s0 + 0.6))
            m = api.match(mix, f'{ctx} and {what}', alts=[f'{ctx} alone', f'{ctx} and a drum hit'], start=s0, end=s1)
            e = {'sound': c['sound'], 't': c['t'], 'frame': c['frame'], 'context': ctx, 'p': round(m['p_vs_alts'], 3), 'z': round(m['z'], 2),
                 'alts': {x['query']: round(x['p'], 3) for x in m['alts']}}
            out.append(e)
            print(f"{kind:6s} {c['sound']:10s} {c['t']:6.2f}s over '{ctx}': {100 * e['p']:.0f} % (z {e['z']:+.1f})", flush=True)
        res[kind + '_effects'] = out
    m = api.match(A('audio', 'sfx', 'murmur.flac'), WHAT['murmur'],
                  alts=['a man saying a word', 'a man humming a note', 'a soft cartoon boop', 'a man coughing'])
    res['murmur_alone'] = {'p': round(m['p_vs_alts'], 3), 'z': round(m['z'], 2), 'alts': {x['query']: round(x['p'], 3) for x in m['alts']}}
    print('murmur alone', res['murmur_alone'])
    try:
        tl = api.timeline(A('audio', 'brain_mix.wav'), video=video if os.path.exists(video) else None)
    except ValueError as e:
        print('timeline with the video failed:', e); tl = api.timeline(A('audio', 'brain_mix.wav'))
    res['timeline'] = tl.get('summary') if isinstance(tl, dict) else str(tl)
    if isinstance(tl, dict):
        for k in ('sync', 'cuts'):
            if k in tl: res[k] = tl[k]
    print(res['timeline'][:1500])
    json.dump(res, open(A('audio', 'brain_listen.json'), 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
