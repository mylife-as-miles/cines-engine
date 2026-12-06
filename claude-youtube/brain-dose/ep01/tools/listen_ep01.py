#!/usr/bin/env python3
"""Hear the Ep01 pilot mix the way a viewer would: the words, the foley, the gag at the switch, the box snap.

    /home/user/leonxlnx/earshot/.venv/bin/python tools/listen_ep01.py [--video out/ep01_pilot_0045.mp4]
        -> audio/listen_report.json

- words: Whisper (large-v3-turbo, local) on audio/ep01_pilot_mix.wav against audio/vo/script.json (numbers and
  hyphens normalised as in tools/vo_ep01.py: "$12" and "twelve-dollar" both read "twelve dollar");
- foley: each distinct effect in the mix (audio/mix_report.json), a forced choice between "<what is around it> and
  <the effect>", the same alone, and the same with a drum hit (earshot), in a window from just before it; what is
  around it is read from the stems (the narrator, the chamber music, or the room);
- the switch: the music before it against the silence after it (the music must stop dead);
- earshot's timeline of the mix against the picture.
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); EP01 = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import vo_ep01                     # noqa: E402  (pop-test vo, patched for this episode)
vo = vo_ep01.vo
import mix_ep01 as mx              # noqa: E402

A = lambda *p: os.path.join(EP01, *p)
WHAT = {'heel_1': 'a single high-heel click on a marble floor', 'heel_2': 'a single high-heel click on a marble floor',
        'switch': 'a light switch clicking off', 'fold': 'a large sheet of card being folded with a soft whoosh',
        'card_1': 'a paper card fluttering past', 'card_2': 'a paper card fluttering past', 'card_3': 'a paper card fluttering past',
        'hook': 'a small metal clip snapping onto a post', 'box': 'a cardboard shoe box lid snapping shut',
        # pilot revision 2
        'popup_1': 'a paper pop-up card springing open', 'popup_2': 'a paper pop-up card springing open',
        'popup_3': 'a paper pop-up card springing open', 'confetti': 'a tiny party popper puff of confetti',
        'cloth': 'a small tablecloth flapping', 'slide': 'a small table sliding across a floor', 'loom': 'a slow rising whoosh',
        'zip': 'a quick papery swish', 'sock_1': 'a soft footstep in socks', 'sock_2': 'a soft footstep in socks',
        'shoe_on': 'an old leather shoe pulled on', 'salute': 'a crisp salute, a swish and a snap', 'bounce': 'a cardboard lid bouncing',
        'settle': 'a tiny soft tick'}


def context(stems, t):
    i0, i1 = int(max(0, t - 0.3) * mx.SR), int((t + 0.3) * mx.SR)
    lv = {k: mx.loud_curve(v[i0:i1], 0.1).max() if i1 > i0 else -99 for k, v in stems.items()}
    if lv.get('vo', -99) > lv.get('music', -99) - 6 and lv.get('vo', -99) > -40: return 'a man talking calmly'
    if lv.get('music', -99) > -45: return 'quiet chamber music'
    return 'a quiet room'


def main():
    from earshot import api
    a = sys.argv[1:]
    video = A(a[a.index('--video') + 1]) if '--video' in a else A('out', 'ep01_pilot_0045.mp4')
    rep = json.load(open(A('audio', 'mix_report.json')))
    script = json.load(open(A('audio', 'vo', 'script.json')))
    mixf = A('audio', 'ep01_pilot_mix.wav')
    res = {}
    r = vo.transcribe(vo.load(mixf, 16000))
    ref = [w for l in script['lines'] for w in vo.norm_words(l['text'])]
    errs, ops = vo.word_errors(ref, vo.norm_words(r['text']))
    res['whisper'] = {'word_errors': errs, 'words': len(ref), 'ops': ops, 'heard': r['text'].strip()}
    print('whisper:', errs, 'of', len(ref), ops, flush=True)
    vo._ASR.clear()
    stems = {k: mx.load(A('audio', 'stems', f'ep01_{k}.flac')) for k in ('vo', 'music', 'fx', 'bed')}
    out = []; seen = set()
    for c in rep['cues']:
        key = (c['sound'][:4], round(c['t'], 2))
        if c['sound'] not in WHAT or key in seen: continue
        if c['class'] == 'texture': continue                  # the steps are a texture, not a gag: heard as a group below
        seen.add(key); what = WHAT[c['sound']]; ctx = context(stems, c['t'])
        s0 = max(0.0, c['start'] - 0.05); s1 = min(rep['duration_s'], max(c['t'] + 0.45, s0 + 0.6))
        m = api.match(mixf, f'{ctx} and {what}', alts=[f'{ctx} alone', f'{ctx} and a drum hit'], start=s0, end=s1)
        e = {'sound': c['sound'], 'at': c['at'], 't': c['t'], 'frame': c['frame'], 'attack_frame': c['attack_frame'], 'context': ctx,
             'p': round(m['p_vs_alts'], 3), 'z': round(m['z'], 2), 'alts': {x['query']: round(x['p'], 3) for x in m['alts']}}
        out.append(e)
        print(f"{c['sound']:7s} {str(c['at']):18s} {c['t']:6.2f}s over '{ctx}': {100 * e['p']:.0f} % (z {e['z']:+.1f})", flush=True)
    res['effects'] = out
    # the steps, as groups
    steps = [c for c in rep['cues'] if c['class'] == 'texture' and c['sound'].startswith('heel')]
    grp = {}
    for c in steps: grp.setdefault('museum' if c['t'] < 20 else 'wardrobe', []).append(c['t'])
    res['steps'] = {}
    for g, ts in grp.items():
        ctx = context(stems, float(np.mean(ts)))
        m = api.match(mixf, f'{ctx} and footsteps of hard heels walking', alts=[f'{ctx} alone', f'{ctx} and a clock ticking'],
                      start=min(ts) - 0.1, end=max(ts) + 0.3)
        res['steps'][g] = {'span': [min(ts), max(ts)], 'context': ctx, 'p': round(m['p_vs_alts'], 3), 'z': round(m['z'], 2),
                           'alts': {x['query']: round(x['p'], 3) for x in m['alts']}}
        print(f"steps {g}: {100 * m['p_vs_alts']:.0f} % (z {m['z']:+.1f}) over '{ctx}'", flush=True)
    # the switch: music before, silence after
    sw = rep['band']['switch attack']
    pre = api.match(mixf, 'pompous baroque chamber music with strings and harpsichord', alts=['silence', 'a quiet empty room'], start=sw - 2.0, end=sw - 0.05)
    i = int((sw + 0.006) * mx.SR)                          # after it: read from the stems (the fold starts 83 ms on)
    e2 = rep['band'].get('E2 entry', sw + 2.0)             # up to E2's entry (revision 2: 1.13 s after the switch)
    res['switch'] = {'music_before_p': round(pre['p_vs_alts'], 3), 'music_silent_until_s': round(e2, 3),
                     'music_stem_peak_after_dbfs': round(float(mx.db(np.abs(stems['music'][i:int(e2 * mx.SR)]).max() + 1e-12)), 1),
                     'bed_stem_peak_until_fold_dbfs': rep['band']['bed peak between the switch and the fold (dBFS)']}
    print('switch:', res['switch'], flush=True)
    try:
        tl = api.timeline(mixf, video=video if os.path.exists(video) else None)
    except ValueError as e:
        print('timeline with the video failed:', e); tl = api.timeline(mixf)
    res['timeline'] = tl.get('summary') if isinstance(tl, dict) else str(tl)
    if isinstance(tl, dict):
        for k in ('sync', 'cuts'):
            if k in tl: res[k] = tl[k]
    print(res['timeline'][:2500])
    json.dump(res, open(A('audio', 'listen_report.json'), 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
