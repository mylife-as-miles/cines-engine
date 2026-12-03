"""Listen to the finished mix with earshot: the music beds (on the music stem), the story's windows and the busiest
narration windows (on the mix), the key effects over the voice, and the end screen. (I Told One Person's tool, re-written
for Your Mum Discovers WhatsApp.)

  python3 tools/listen_mix.py [--mix out/mix_test]     -> <mix dir>/listen.json   (one earshot process via tools/ears.py)

Beds: each music span in report.json is matched (on stems/music.flac, past its fades) against what it must be (warm,
playful and light / a held suspense note / tender and gentle / a close that ends on a chord) and what it must not be (a
song with vocals, someone singing, chanting, a heavy drum beat, dark music). Narration: the three 8 s windows with the
most effect cues, plus the windows the story leans on, each matched on the mix against 'a person talking over soft
background music' with the ways it can fail as alternatives. Key effects: for each, a window around where report.json says
it was placed, matched against 'a person talking, with <the effect>' and the same talking without it. The end screen:
does the closing bed end on a final chord. Run it after build_mix.py, and never at the same time as a render or a mix
(15 GB of RAM, no swap).
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIX = os.path.abspath(sys.argv[sys.argv.index('--mix') + 1]) if '--mix' in sys.argv else os.path.join(ROOT, 'out', 'mix')
EARSHOT_PY = os.environ.get('EARSHOT_PY', '/home/user/leonxlnx/earshot/.venv/bin/python')
LIGHT = 'warm, playful, light background music with ukulele, pizzicato strings, acoustic guitar and a cheeky clarinet'
BED_WANT = {'main_a': LIGHT, 'main_b': LIGHT,
            'hold': 'a held suspenseful note on tremolo strings, building anticipation',
            'tender': 'tender, gentle, heartfelt music with a soft nylon guitar, a felt piano and soft strings',
            'end': 'warm, gentle, content music with guitar, ukulele and pizzicato that ends on a final chord'}
BED_NOT = ['a pop song with vocals', 'a person singing', 'people chanting', 'a choir singing', 'a heavy drum beat', 'a horror movie score']
VOICE_Q = 'a person talking over soft background music'
VOICE_ALTS = ['background music drowning out a voice', 'loud sound effects drowning out a voice', 'a person talking with no music',
              'people chanting']
STORY = [('the hook: Mum and the app, the phone hopping', 0.0, 8.0), ('the five cards, the heartbeat', 7.7, 16.6),
         ('message one: 6 a.m., the buzz, the rose, the glitter', 16.6, 31.0), ('sent to you, the group, a number; the blessed stranger', 31.0, 45.4),
         ('message two: the forward, the lemon halo', 45.4, 58.5), ('same mum, the chain letter, ten people', 58.5, 72.7),
         ('message three: call me, the maths', 72.7, 90.3), ('the heart monitor, the scoreboard, have you eaten', 90.3, 99.3),
         ('the emergency stop-down, quick pause, SUBSCRIBE', 97.0, 110.7), ('the final boss (stop-down), the voice note', 110.7, 125.1),
         ('the kettle, the door, the rice', 125.0, 132.7), ('six topics, bye bye bye, anyway call me', 132.7, 152.3),
         ('message five: typing, the hold', 152.3, 164.6), ('"Okay." (stop-down), the trombone, the delete run', 164.0, 172.8),
         ('the translation', 172.8, 197.0), ('the heart; three small things', 197.0, 218.3), ('the voice note back; keep one', 218.3, 229.0),
         ('so your mum discovered WhatsApp; the comments', 229.0, 243.6)]
# key effects over the voice: (cue names in the cue sheet, what it is, seconds before and after where it was placed)
KEY_FX = [(('msg_card',), 'a message notification pop', 0.05, 0.6), (('buzz',), 'a phone vibrating on a table', 0.05, 1.2),
          (('glitter_fall',), 'magical sparkles twinkling', 0.05, 2.0), (('angelic_chord',), 'a heavenly harp glissando', 0.05, 1.5),
          (('ominous_sting',), 'a comedic dramatic sting', 0.05, 1.0), (('monitor_beeps',), 'a heart rate monitor beeping faster and faster', 0.05, 1.2),
          (('crowd_cheer',), 'a crowd cheering', 0.05, 1.8), (('button_press',), 'a button pressed with a click and a chime', 0.05, 0.8),
          (('whoosh',), 'a fast whoosh', 0.05, 0.5), (('boss_slam',), 'an 8-bit video game boss sound', 0.05, 1.6),
          (('kettle_whistle',), 'a kettle whistling', 0.05, 1.8), (('door_slam',), 'a door slamming shut', 0.05, 0.6),
          (('sad_trombone',), 'a sad trombone', 0.05, 1.8), (('keyboard_delete',), 'a keyboard key pressed repeatedly', 0.05, 1.4),
          (('heart_pop',), 'a cute bubbly pop with a chime', 0.05, 0.6), (('drum_roll',), 'a snare drum roll', 0.05, 2.5),
          (('card_drop',), 'a card dropped into a glass jar', 0.05, 0.5), (('meow',), 'a cat meowing', 0.05, 1.2)]


def summary_pct(s):
    return dict((m.group(1), float(m.group(2).replace('<1', '0.5').replace('>99', '99.5'))) for m in
                re.finditer(r"'([^']+)' ([<>]?\d+)%", s[s.find('Forced choice'):s.find('It sounds')] if 'Forced choice' in s else ''))


def main():
    rep = json.load(open(os.path.join(MIX, 'report.json')))
    mix, music = os.path.join(MIX, 'mum_mix.wav'), os.path.join(MIX, 'stems', 'music.flac')
    jobs = []
    for sp in rep['music']:
        a, b = sp['t0'] + 2.0, sp['t1'] - 2.0
        if b - a < 6 and sp['var'] != 'hold': continue
        jobs.append({'key': f"bed {sp['var']} {sp['t0']:.1f}-{sp['t1']:.1f}", 'op': 'match', 'path': music, 'start': a, 'end': b,
                     'query': BED_WANT[sp['var']], 'alts': BED_NOT})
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
    json.dump(out, open(os.path.join(MIX, 'listen.json'), 'w'), indent=1)
    print('wrote', os.path.relpath(os.path.join(MIX, 'listen.json'), ROOT))


if __name__ == '__main__':
    main()
