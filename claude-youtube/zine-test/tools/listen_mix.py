"""Listen to the finished ident soundtrack with earshot.

  /home/user/leonxlnx/earshot/.venv/bin/python tools/listen_mix.py [--video out/zine_ident_test.mp4]
      -> audio/listen.json

1. The sting (audio/sting.wav): every 1.25 s window, AudioSet's voice labels (Singing, Speech, Shout ...) and a forced
   choice between instrumental punk and punk with a voice: is there anyone singing anywhere?
2. The hero effects in the mix: for each, the window from 0.1 s before to 0.4 s after it, as a forced choice between
   "punk rock music with <the effect>" and the music alone (and the nearest confusions). Short sounds under a wall
   of guitars are hard for it; a fail is evidence, the ear decides.
3. earshot's timeline of the mix (events, sections, loudness), with sync against the video's cuts when given.
"""
import json, os, sys
from earshot import api

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
A = lambda *p: os.path.join(ROOT, *p)
VOCAL = ('Singing', 'Speech', 'Shout', 'Male singing', 'Female singing', 'Vocal music', 'Choir', 'Yell', 'Rapping',
         'Male speech, man speaking', 'Female speech, woman speaking', 'Chant', 'Human voice', 'Narration, monologue', 'Screaming')
HEROES = {   # cue sound -> what it should read as over the band
    'cassette_play': 'a cassette player button clicked',
    'stamp_1': 'a rubber stamp thumped down',
    'lid_slam': 'a photocopier lid slammed shut',
    'copier_pass': 'a photocopier machine whirring',
    'tape_rip_1': 'sticky tape ripped off a roll',
    'type_run_l': 'typing on an old typewriter',
    'static_1': 'a burst of radio static',
    'paper_tear_1': 'paper being torn',
    'cassette_stop': 'a cassette player button clicked',
}


def main():
    a = sys.argv[1:]
    video = a[a.index('--video') + 1] if '--video' in a else None
    res = {'sting': [], 'effects': [], 'timeline': None}
    st = A('audio', 'sting.wav'); t = 0.0
    while t + 1.25 <= 10.0 + 1e-6:
        d = api.describe(st, start=t, end=t + 1.25, top=4)
        lab = {e['label']: e['p'] for e in d.get('audioset', [])}
        voc = max([lab.get(k, 0.0) for k in VOCAL] + [0.0])
        m = api.match(st, 'loud instrumental punk rock: drums and distorted electric guitar, no voice',
                      alts=['punk rock with a man shouting vocals', 'a rock band with a singer singing'], start=t, end=t + 1.25)
        res['sting'].append({'t': t, 'vocal_label': round(voc, 3), 'p_instrumental': m['p_vs_alts'], 'labels': list(lab.items())[:4]})
        print(f"sting {t:5.2f}s vocal {voc:.2f} instrumental {100 * m['p_vs_alts']:.0f} %  {list(lab.items())[:3]}", flush=True)
        t += 1.25
    rep = json.load(open(A('audio', 'mix_report.json')))
    mix = A('audio', 'ident_mix.wav'); done = set()
    for c in rep['cues']:
        if c['sound'] not in HEROES or c['sound'] in done: continue
        done.add(c['sound']); what = HEROES[c['sound']]
        s0 = max(0.0, c['t'] - 0.1); s1 = min(10.0, c['t'] + 0.4)
        m = api.match(mix, f'punk rock music with {what}', alts=['punk rock music alone', 'punk rock music with a drum fill'], start=s0, end=s1)
        e = {'sound': c['sound'], 't': c['t'], 'query': what, 'p': m['p_vs_alts'], 'z': m['z'], 'alts': {x['query']: x['p'] for x in m['alts']}}
        res['effects'].append(e)
        print(f"{c['sound']:15s} {c['t']:5.2f}s '{what}': {100 * e['p']:.0f} % (z {e['z']:+.1f})", flush=True)
    tl = api.timeline(mix, video=video if video and os.path.exists(video) else None)
    res['timeline'] = tl.get('summary') if isinstance(tl, dict) else str(tl)
    print(res['timeline'])
    if isinstance(tl, dict):
        for k in ('sync', 'cuts', 'events', 'sections'):
            if k in tl: res[k] = tl[k]
    json.dump(res, open(A('audio', 'listen.json'), 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
