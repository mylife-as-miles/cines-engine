"""Listen to the finished mix with earshot: the story's windows and the busiest narration windows (on the mix), the
key effects over the voice, the clock's tick bed, and the end screen. (Your Mum Discovers WhatsApp's tool, re-written for
POV: Someone Says Just Say a Few Words: the music is the code score played whole, already heard section by section by
tools/score_build.py and fw listening, so here the music is judged in the mix.)

  python3 tools/listen_mix.py     -> out/mix_listen.json   (one earshot process via tools/ears.py)

Narration: the three 8 s windows with the most effect cues, plus each chapter, matched on out/mix.wav against 'a person
talking over soft background music' with the ways it can fail as alternatives. Key effects: for each, a window around
where out/mix_report.json says it was placed, matched against 'a person talking, with <the effect>' and the same talking
without it. The tick bed: each span, 'a person talking with a clock ticking'. The end screen: does the closing groove end
on a final chord. Run it after build_mix.py, and never at the same time as a render or a mix (15 GB of RAM, no swap).
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'out')
EARSHOT_PY = os.environ.get('EARSHOT_PY', '/home/user/leonxlnx/earshot/.venv/bin/python')
VOICE_Q = 'a person talking over soft background music'
VOICE_ALTS = ['background music drowning out a voice', 'loud sound effects drowning out a voice', 'a person talking with no music',
              'people chanting']
STORY = [('Q01 the wedding, the MC, the clock', 0.0, 23.7), ('Q02 the walk, the claps, the mic', 23.7, 50.2),
         ('Q02 "Silence." (stop-down), the brain leaves', 49.0, 54.2), ('Q03 mistake one: the photocopier', 54.2, 69.5),
         ('Q04 mistake two: a trap with a microphone', 69.5, 78.3), ('Q05 quick pause (stop-down), subscribe', 78.0, 88.2),
         ('Q06 mistake three: the life story waltz', 88.2, 117.7), ('Q07 pause the clock (stop-down), the rescue plan', 117.7, 150.5),
         ('Q08 how it sounds: the demo speech', 150.5, 179.0), ('Q09 back to the wedding, the rice is cold', 179.0, 197.3),
         ('Q10 tell me; see you', 197.3, 207.0)]
# key effects over the voice: (cue names in the cue sheet, what it is, seconds before and after where it was placed)
KEY_FX = [(('clock_card',), 'a heavy sign swinging down on a chain and clanking to a stop', 0.05, 1.3),
          (('chair_scrape',), 'a chair scraping on a wooden floor', 0.05, 1.0),
          (('clap_crowd',), 'a crowd applauding', 0.05, 2.5), (('mic_feedback',), 'microphone feedback squeal', 0.05, 1.2),
          (('tumbleweed',), 'a lonely desert wind howling', 0.05, 2.5), (('door_shut',), 'a door swinging shut with a latch click', 0.05, 1.0),
          (('photocopier',), 'a photocopier making copies', 0.05, 2.4), (('splash',), 'something dropped into water, a splash', 0.05, 1.0),
          (('crowd_laugh',), 'a group of people laughing', 0.05, 2.5), (('cheer',), 'a crowd cheering', 0.05, 2.0),
          (('heartbeat',), 'a heart pounding', 0.05, 2.6), (('bell',), 'a bell ding', 0.05, 1.2), (('stamp',), 'a heavy thud', 0.05, 0.5),
          (('trap_snap',), 'a trap snapping shut', 0.1, 0.6)]


def summary_pct(s):
    return dict((m.group(1), float(m.group(2).replace('<1', '0.5').replace('>99', '99.5'))) for m in
                re.finditer(r"'([^']+)' ([<>]?\d+)%", s[s.find('Forced choice'):s.find('It sounds')] if 'Forced choice' in s else ''))


def main():
    rep = json.load(open(os.path.join(OUT, 'mix_report.json')))
    mix = os.path.join(OUT, 'mix.wav')
    jobs = []
    ts = np.array([c['placed_t'] for c in rep['effects']['cues']]); T = float(rep['total'])
    starts = np.arange(0, T - 16, 0.5); counts = [int(((ts >= s) & (ts < s + 8)).sum()) for s in starts]
    busy = []
    for i in np.argsort(counts)[::-1]:
        s = float(starts[i])
        if all(abs(s - b) >= 8 for b, _ in busy): busy.append((s, counts[i]))
        if len(busy) == 3: break
    for s, n in busy:
        jobs.append({'key': f'busiest {s:.1f}-{s + 8:.1f} ({n} effects)', 'op': 'match', 'path': mix, 'start': s, 'end': s + 8,
                     'query': VOICE_Q, 'alts': VOICE_ALTS})
    for b in rep['effects']['beds']:
        if b['bed'] == 'clock_tick' and b['t1'] - b['t0'] >= 1.0:
            jobs.append({'key': f"tick bed {b['t0']:.1f}-{b['t1']:.1f}", 'op': 'match', 'path': mix, 'start': b['t0'], 'end': b['t1'],
                         'query': 'a person talking with a clock ticking', 'alts': ['a person talking over soft background music',
                                                                                 'a person talking with no other sound']})
    for name, a, b in STORY:
        jobs.append({'key': f'{name} {a:.1f}-{b:.1f}', 'op': 'match', 'path': mix, 'start': a, 'end': b, 'query': VOICE_Q, 'alts': VOICE_ALTS})
    for names, q, pre, post in KEY_FX:
        for c in rep['effects']['cues']:
            if c['cue'] in names:
                a0, b0 = c['placed_t'] - pre, c['placed_t'] + post
                jobs.append({'key': f"effect: {c['cue']} ({c['file']}) {a0:.1f}-{b0:.1f}, heard {c['heard_re_voice_db']} dB", 'op': 'match', 'path': mix,
                             'start': a0, 'end': b0, 'query': 'a person talking, with ' + q,
                             'alts': ['a person talking over soft background music', 'a person talking with no other sound']})
    jobs.append({'key': f'end screen {T - 8:.1f}-{T:.1f}', 'op': 'match', 'path': mix, 'start': T - 8.0, 'end': T,
                 'query': 'warm, gentle music ending on a final chord', 'alts': ['a person talking', 'a pop song with vocals', 'music cut off abruptly', 'silence']})
    jobs.append({'key': 'describe end screen', 'op': 'describe', 'path': mix, 'start': T - 8.0, 'end': T})
    jf = tempfile.mktemp(suffix='.json'); rf = jf + '.out'; json.dump(jobs, open(jf, 'w'))
    subprocess.run([EARSHOT_PY, os.path.join(ROOT, 'tools', 'ears.py'), jf, rf, '--threads', os.environ.get('EARSHOT_THREADS', '3')],
                   check=True, capture_output=True)
    res = json.load(open(rf)); os.remove(jf); os.remove(rf); out = {}
    for j in jobs:
        r = res.get(j['key'], {}); s = r.get('summary', '') or r.get('error', '')
        fc = summary_pct(s) if j['op'] == 'match' else {}
        out[j['key']] = {'query': j.get('query'), 'forced_choice': fc, 'verdict': r.get('verdict'), 'z': r.get('z'), 'summary': s}
        top = ', '.join(f'{k} {v:g}%' for k, v in sorted(fc.items(), key=lambda kv: -kv[1])[:3])
        print(f"{j['key'][:80]:80s} {top if fc else s[:200]}")
    json.dump(out, open(os.path.join(OUT, 'mix_listen.json'), 'w'), indent=1)
    print('wrote out/mix_listen.json')


if __name__ == '__main__':
    main()
