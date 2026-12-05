"""Listen to the finished ident soundtrack with earshot.

  /home/user/leonxlnx/earshot/.venv/bin/python tools/listen_mix.py [--video out/stitch_ident_test.mp4] [--timeline-only]
      -> audio/listen.json

Adapted from claude-youtube/zine-test/tools/listen_mix.py.
1. The sting (audio/sting.wav): every 1.25 s window, AudioSet's voice labels (Singing, Speech, Humming, Choir ...) and a
   forced choice between the instrumental ensemble and the same with a voice: does anyone sing or hum anywhere?
2. The story and hero effects in the mix: for each, the window from 0.1 s before to 0.5 s after it, as a forced choice
   between "gentle folk music with <the effect>" and the music alone. Short, quiet foley under music is hard for it; a
   fail is evidence, the ear decides.
3. earshot's description and timeline of the mix (events, loudness), with sync against the video when given.
"""
import json, os, sys
from earshot import api

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
A = lambda *p: os.path.join(ROOT, *p)
VOCAL = ('Singing', 'Speech', 'Shout', 'Male singing', 'Female singing', 'Child singing', 'Vocal music', 'Choir', 'Yell',
         'Humming', 'Whistling', 'Male speech, man speaking', 'Female speech, woman speaking', 'Chant', 'Human voice',
         'Narration, monologue', 'A capella', 'Lullaby')
MUSIC = 'gentle instrumental folk music with a music box, a celesta and a guitar'
HEROES = {   # cue sound -> what it should read as over the music
    'hoop_tighten': 'a small screw turned, clicking',
    'stitch_run_l': 'a needle and thread stitching through fabric',
    'thread_draw': 'a thread pulled through fabric',
    'button_drop': 'a small button dropped on a table',
    'needle_1': 'a needle piercing fabric',
    'chime': 'a music box chime',
    'snip': 'scissors snipping',
    'bird': 'a small bird chirping',
}


def main():
    a = sys.argv[1:]
    video = A(a[a.index('--video') + 1]) if '--video' in a else None
    res = {'sting': [], 'effects': [], 'describe': None, 'timeline': None}
    if '--timeline-only' in a and os.path.exists(A('audio', 'listen.json')):   # keep 1 and 2, redo 3 (after a new render)
        res = json.load(open(A('audio', 'listen.json')))
    st = A('audio', 'sting.wav'); t = 0.0 if '--timeline-only' not in a else 99.0
    while t + 1.25 <= 10.0 + 1e-6:
        d = api.describe(st, start=t, end=t + 1.25, top=5)
        lab = {e['label']: e['p'] for e in d.get('audioset', [])}
        voc = max([lab.get(k, 0.0) for k in VOCAL] + [0.0])
        m = api.match(st, 'gentle instrumental folk music: a music box, a celesta, a glockenspiel and a nylon-string guitar, no voice',
                      alts=['a folk song with a woman singing softly', 'a choir singing', 'a person humming a tune'], start=t, end=t + 1.25)
        res['sting'].append({'t': t, 'vocal_label': round(voc, 3), 'p_instrumental': round(m['p_vs_alts'], 3),
                             'alts': {x['query']: round(x['p'], 3) for x in m['alts']}, 'labels': list(lab.items())[:4]})
        print(f"sting {t:5.2f}s vocal {voc:.2f} instrumental {100 * m['p_vs_alts']:.0f} %  {list(lab.items())[:3]}", flush=True)
        t += 1.25
    rep = json.load(open(A('audio', 'mix_report.json')))
    mix = A('audio', 'ident_mix.wav'); done = set()
    for c in (rep['cues'] if '--timeline-only' not in a else []):
        if c['sound'] not in HEROES or c['sound'] in done: continue
        done.add(c['sound']); what = HEROES[c['sound']]
        s0 = max(0.0, c['t'] - 0.1); s1 = min(10.0, c['t'] + 0.5)
        if c['align'] == 'start': s0, s1 = max(0.0, c['t'] - 0.05), min(10.0, c['t'] + 0.7)
        m = api.match(mix, f'{MUSIC} and {what}', alts=[f'{MUSIC} alone', f'{MUSIC} and a drum hit'], start=s0, end=s1)
        e = {'sound': c['sound'], 't': c['t'], 'window': [round(s0, 3), round(s1, 3)], 'query': what, 'p': round(m['p_vs_alts'], 3), 'z': round(m['z'], 2),
             'alts': {x['query']: round(x['p'], 3) for x in m['alts']}}
        res['effects'].append(e)
        print(f"{c['sound']:13s} {c['t']:5.2f}s '{what}': {100 * e['p']:.0f} % (z {e['z']:+.1f})", flush=True)
    res['describe'] = api.describe(mix).get('summary')
    print(res['describe'])
    try: tl = api.timeline(mix, video=video if video and os.path.exists(video) else None)
    except ValueError as e: print('timeline with the video failed:', e, '- without it'); tl = api.timeline(mix)
    res['timeline'] = tl.get('summary') if isinstance(tl, dict) else str(tl)
    print(res['timeline'])
    if isinstance(tl, dict):
        for k in ('sync', 'cuts', 'events', 'sections'):
            if k in tl: res[k] = tl[k]
    json.dump(res, open(A('audio', 'listen.json'), 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
