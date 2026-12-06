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

    /home/user/leonxlnx/earshot/.venv/bin/python tools/listen_ep01.py --episode [--video out/ep01_full.mp4]
        -> audio/listen_report_ep01.json

The episode's checks (a reduced set, on audio/ep01_full_mix.wav, its stems and mix_report_ep01.json): Whisper on the
whole mix against every line of the script; the forced choice for the story and hero effects of acts 2-5 that have a
description in EP_WHAT; the bells' clear space (the music stem's loudness through each bell against the second before
it); the dead cuts (the music stem after the drill and after the freeze is digital silence until the next piece); and,
when the mp4 exists, the delivered file itself: its frame count, its video stream's MD5 against Look's
out/ep01_full_picture.mp4, its AAC's loudness and decoded true peak, the AAC's lag against the WAV at every story and
hero effect, and earshot's timeline of the mp4 (its own audio and picture cuts) with every onset-aligned effect as a cue.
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


EP_WHAT = {'bell_1': 'a small cafe counter bell ringing', 'bell_2': 'a small cafe counter bell ringing', 'bell_shop': 'a shop bell ringing',
           'teacup': 'a teacup set down on its saucer', 'drill': 'a power drill rattling', 'clink_1': 'two wine glasses clinking',
           'clink_2': 'two wine glasses clinking', 'cork_pop': 'a cork popped out of a wine bottle', 'dome': 'a glass dome set down',
           'stamp': 'a rubber stamp thumped onto paper', 'stamp_2': 'a rubber stamp thumped onto paper', 'thunk': 'a heavy wooden block landing',
           'flip': 'a large paper page flipping', 'swing_page': 'a large paper page whooshing past', 'box': 'a cardboard shoe box lid snapping shut',
           'scuff': 'a shoe scuffing on a pavement', 'fold': 'a large sheet of card being folded with a soft whoosh', 'loom': 'a slow rising whoosh',
           'bounce': 'a cardboard box landing', 'slam': 'a big rubber stamp slammed down hard on a desk'}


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


def episode():
    from earshot import api
    a = sys.argv[1:]
    video = A(a[a.index('--video') + 1]) if '--video' in a else A('out', 'ep01_full.mp4')
    rep = json.load(open(A('audio', 'mix_report_ep01.json')))
    script = json.load(open(A('audio', 'vo', 'script.json')))
    mixf = A('audio', 'ep01_full_mix.wav'); SR = mx.SR
    res = {'about': 'tools/listen_ep01.py --episode on ' + os.path.relpath(mixf, EP01)}
    r = vo.transcribe(vo.load(mixf, 16000))
    ref = [w for l in script['lines'] for w in vo.norm_words(l['text'])]
    errs, ops = vo.word_errors(ref, vo.norm_words(r['text']))
    res['whisper'] = {'word_errors': errs, 'words': len(ref), 'ops': ops, 'heard': r['text'].strip()}
    print('whisper:', errs, 'of', len(ref), ops, flush=True)
    vo._ASR.clear()
    stems = {k: mx.load(A('audio', 'stems', f'ep01_full_{k}.flac')) for k in ('vo', 'music', 'fx', 'bed')}
    out = []
    for c in rep['cues']:
        if c['t'] < 47.6 or c['class'] not in ('story', 'hero') or c['sound'] not in EP_WHAT: continue
        what = EP_WHAT[c['sound']]; ctx = context(stems, c['t'])
        s0 = max(0.0, c['start'] - 0.05); s1 = min(rep['duration_s'], max(c['t'] + 0.45, s0 + 0.6))
        m = api.match(mixf, f'{ctx} and {what}', alts=[f'{ctx} alone', f'{ctx} and a drum hit'], start=s0, end=s1)
        e = {'sound': c['sound'], 'at': c['at'], 't': c['t'], 'frame': c['frame'], 'attack_frame': c['attack_frame'], 'context': ctx,
             'unmasked_db': c['unmasked_db'], 'p': round(m['p_vs_alts'], 3), 'z': round(m['z'], 2), 'alts': {x['query']: round(x['p'], 3) for x in m['alts']}}
        out.append(e)
        print(f"{c['sound']:10s} {str(c['at']):22s} {c['t']:7.2f}s over '{ctx}': {100 * e['p']:.0f} % (z {e['z']:+.1f}), unmasked {c['unmasked_db']} dB", flush=True)
    res['effects'] = out
    mus = stems['music']; res['bells'] = []
    for c in rep['cues']:
        if c['sound'] in ('bell_1', 'bell_2') and c['class'] == 'story':
            i = int(c['t'] * SR); lc = mx.loud_curve(mus[i - SR:i + int(1.5 * SR)], 0.4)
            pre, through = float(lc[:int(0.8 * SR)].max()), float(lc[int(1.0 * SR):].max())
            res['bells'].append({'at': c['at'], 't': c['t'], 'music_before_lufs': round(pre, 1), 'music_through_bell_lufs': round(through, 1),
                                 'music_dip_db': round(pre - through, 1), 'bell_unmasked_db': c['unmasked_db']})
            print('bell', res['bells'][-1], flush=True)
    pieces = rep['music_pieces']; res['dead_cuts'] = {}
    for name, nxt in (('wing', 'cafe'), ('cloud C', 'gallery distant')):
        t0, t1 = pieces[name]['timeline'][1] + 0.001, pieces[nxt]['timeline'][0]   # after the cut's own 3 ms ramp
        seg = mus[int(t0 * SR):int(t1 * SR)]
        res['dead_cuts'][name] = {'from_s': t0, 'to_s': t1, 'music_stem_peak_dbfs': round(float(mx.db(np.abs(seg).max() + 1e-12)), 1)}
        print('dead cut', name, res['dead_cuts'][name], flush=True)
    if os.path.exists(video):
        res['mp4'] = mp4_checks(video, rep, mixf)
        # the timeline on the mp4 itself (its AAC and its picture cuts), with every onset-aligned effect as a cue
        sheet = {'fps': 24, 'events': [{'f': c['frame'], 'kind': 'foley', 'id': f"{c['at'] if isinstance(c['at'], str) else c['at'][0]}:{c['sound']}"}
                                       for c in rep['cues'] if c['align'] in ('onset', 'main')]}
        tl = api.timeline(video, cues=sheet)
        res['timeline'] = tl.get('summary') if isinstance(tl, dict) else str(tl)
        if isinstance(tl, dict):
            for k in ('sync', 'cuts'):
                if k in tl: res[k] = tl[k]
        print(res['timeline'][:2500])
    else:
        res['timeline'] = f'not run: {os.path.relpath(video, EP01)} does not exist yet'
    json.dump(res, open(A('audio', 'listen_report_ep01.json'), 'w'), indent=1, default=str)


def mp4_checks(video, rep, mixf):
    """the delivered file: its frames and lengths, its video stream against Look's picture (MD5), its AAC's loudness
    and decoded true peak (4x oversampled), and the AAC's lag against the WAV master at the story and hero effects"""
    import subprocess
    import mix_ep01_full as mf
    pic = A('out', 'ep01_full_picture.mp4')
    probe = lambda f, s: json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', s, '-count_packets', '-show_entries',
                                                    'stream=codec_name,nb_read_packets,duration,sample_rate,channels,bit_rate',
                                                    '-of', 'json', f], capture_output=True, text=True, check=True).stdout)['streams'][0]
    md5 = lambda f: subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-map', '0:v:0', '-c', 'copy', '-f', 'md5', '-'],
                                   capture_output=True, text=True, check=True).stdout.strip()
    v, a = probe(video, 'v:0'), probe(video, 'a:0')
    m = {'file': os.path.relpath(video, EP01), 'video_frames': int(v['nb_read_packets']), 'video_s': float(v['duration']),
         'audio': f"{a['codec_name']} {a['sample_rate']} Hz {a['channels']} ch {round(int(a.get('bit_rate', 0)) / 1000)} kb/s",
         'audio_s': float(a['duration'])}
    m['picture_frames'] = int(probe(pic, 'v:0')['nb_read_packets'])
    m['video_md5'], m['picture_md5'] = md5(video), md5(pic); m['video_identical'] = m['video_md5'] == m['picture_md5']
    y, w = mx.load(video), mx.load(mixf)
    m['decoded_samples'], m['wav_samples'] = len(y), len(w)
    m['integrated_lufs'] = round(mx.lufs(y), 2); m['true_peak_dbtp'] = round(float(mx.db(mf.true_peaks(y).max())), 2)
    m['ffmpeg_ebur128'] = mx.ebur128(video)
    lags = []
    for c in rep['cues']:
        if c['class'] not in ('story', 'hero'): continue
        i0 = int((c['attack_s'] - 0.05) * mx.SR); n = int(0.25 * mx.SR)
        if i0 < 480 or i0 + n + 480 > min(len(y), len(w)): continue
        ref, seg = w[i0:i0 + n].mean(axis=1), y[i0 - 480:i0 + n + 480].mean(axis=1)
        d = int(np.argmax(np.correlate(seg, ref, mode='valid'))) - 480
        lags.append({'at': c['at'], 'sound': c['sound'], 't': c['attack_s'], 'lag_samples': d})
    m['aac_lag_samples'] = {'events': len(lags), 'max_abs': max(abs(l['lag_samples']) for l in lags) if lags else None,
                            'nonzero': [l for l in lags if l['lag_samples']]}
    print('mp4:', {k: v for k, v in m.items() if k not in ('aac_lag_samples',)}, '| lag', {k: v for k, v in m['aac_lag_samples'].items() if k != 'nonzero'},
          len(m['aac_lag_samples']['nonzero']), 'nonzero', flush=True)
    return m


if __name__ == '__main__':
    episode() if '--episode' in sys.argv else main()
