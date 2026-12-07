"""Listen to the finished mix with earshot: the score's sections (on the music stem), the story's windows and the busiest
narration windows (on the mix), the key effects over the voice, and the end screen. (Your Mum Discovers WhatsApp's
tool, re-written for POV: Your Entire Life Starts Next Monday: the music is the code score, so its sections come from
audio/score/score_gm.json, past their edges and outside its stop-downs.)

  python3 tools/listen_mix.py [--mix out]     -> out/mix_listen.json   (one earshot process via tools/ears.py)

Score sections: each section of 6 s or more is matched (on mix_stems/music.flac) against what it must be (warm, playful,
light Afro-pop; the calm brain's soft lullaby; the sincere steady fix; the warm close) and what it must not be (a song
with vocals, someone singing, chanting, a heavy drum beat, dark music, a generic synthesizer pad). Narration: the three
8 s windows with the most effect cues, plus the windows the story leans on, each matched on the mix against 'a person
talking over soft background music' with the ways it can fail as alternatives. Key effects: for each, a window around
where mix_report.json says it was placed, matched against 'a person talking over music, with <the effect>', the same
without it, and with a bell chime (the score's board sting); in a stop-down, talking with the effect or alone. (Asking
'talking, with X' against 'talking over music' made the music win wherever all three were there.) The end screen: does the closing theme end on a final chord. Run it after build_mix.py, and never at the
same time as a render or a mix (15 GB of RAM, no swap).
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIX = os.path.abspath(sys.argv[sys.argv.index('--mix') + 1]) if '--mix' in sys.argv else os.path.join(ROOT, 'out')
EARSHOT_PY = os.environ.get('EARSHOT_PY', '/home/user/leonxlnx/earshot/.venv/bin/python')
LIGHT = 'warm, playful, light Afro-pop background music with marimba, kalimba, shaker and plucked bass'
SECTION_WANT = {'1': LIGHT, '2': LIGHT, '4': LIGHT,
                '3': 'a soft, calm, gentle lullaby with clarinet and piano',
                '5': 'playful, sneaky comedy music with pizzicato strings',
                '6': 'warm, sincere, steady music with piano and a gentle pulse',
                '7': 'warm, hopeful piano music', '7 the build': 'a warm emotional build with piano and cello',
                '8': 'warm, triumphant, happy music that ends on a final chord',
                '5 tender': 'tender, gentle music with a celesta and soft piano'}
SECTION_NOT = ['a pop song with vocals', 'a person singing', 'people chanting', 'a heavy drum beat', 'a horror movie score',
               'a generic ambient synthesizer pad']
VOICE_Q = 'a person talking over soft background music'
VOICE_ALTS = ['background music drowning out a voice', 'loud sound effects drowning out a voice', 'a person talking with no music',
              'people chanting']
STORY = [('Tuesday, the calendar, MON circled', 0.0, 9.0), ('stay with me; the board drops in; the brain; the timer', 9.0, 21.9),
         ('Monday you: the theatre, five, water, pages, email', 21.9, 30.0), ('a legend; the record scratch; does not exist', 30.0, 38.3),
         ('you invented him; the arrivals hall; the welcome table', 38.2, 52.4), ('Except you (stop-down); Monday arrives; the alarm', 52.4, 59.6),
         ('the calm brain; let\'s do next Monday', 59.6, 73.3), ('postponed; DUE TO MONDAY; quick pause', 73.3, 78.8),
         ('subscribe; remind you; not on Monday', 78.6, 87.7), ('the preparation trap; juggling; 40 videos', 87.7, 99.0),
         ('the domain, the shoes, the app; shopping', 99.0, 111.0), ('the museum; never arrives', 111.0, 122.0),
         ('the ugly Tuesday; fail; awkward (stop-down); seen', 122.0, 128.9), ('the bodyguard; the vault; Fear in a nicer outfit', 128.9, 137.6),
         ('the fix: three steps; shrink it', 137.6, 152.6), ('start ugly; the scales; make tomorrow start itself', 152.6, 175.9),
         ('see, nothing exploded (stop-down)', 175.9, 181.3), ('Monday you arrives; finally', 181.3, 192.0),
         ('the hero was whoever started first', 192.0, 199.9), ('tell me; the jar; see you', 199.9, 208.9)]
# key effects over the voice: (cue names in the cue sheet, what it is, seconds before and after where it was placed)
KEY_FX = [(('board_flap',), 'small plastic flaps clattering', 0.05, 0.9), (('alarm_ring',), 'an alarm clock bell ringing', 0.05, 1.0),
          (('record_scratch',), 'a record scratch', 0.05, 0.6), (('stamp',), 'a heavy stamp thud', 0.05, 0.5),
          (('unzip',), 'a zipper', 0.05, 1.0), (('cash',), 'a cash register', 0.05, 1.2), (('zip_lock',), 'a heavy vault door locking', 0.05, 1.2),
          (('cricket',), 'crickets chirping', 0.05, 1.5), (('spotlight',), 'a big light switch thrown', 0.05, 0.5),
          (('stare_sting',), 'a short comic musical sting', 0.05, 1.0), (('choir_ahh',), 'a choir singing ahh', 0.05, 1.8),
          (('tiny_hello',), 'two soft kalimba notes', 0.05, 0.7), (('card_drop_glass',), 'a card dropped into a glass jar', 0.05, 0.5),
          # preview 3's restaged chapter 7 and the fix round's other new actions (a fifth element: only these files)
          (('tick',), 'a clock ticking', 0.05, 2.2, ('timer_tick+timer_tock',)), (('type_keys',), 'typing on a keyboard', 0.05, 1.6, ('typing_taps',)),
          (('search_typed',), 'typing on a keyboard', 0.05, 0.6), (('notebook_set',), 'a book put down on a table', 0.05, 0.4),
          (('shoes_set',), 'shoes set down on the floor', 0.05, 0.5), (('pop',), 'a small click', 0.05, 0.4, ('play_click',)),
          (('tracker_title',), 'a card slapped down on a table', 0.15, 0.3), (('page_turn',), 'a pencil writing on paper', 0.05, 1.2, ('chalk',)),
          (('doors_slide',), 'a whoosh', 0.05, 0.6)]


def summary_pct(s):
    return dict((m.group(1), float(m.group(2).replace('<1', '0.5').replace('>99', '99.5'))) for m in
                re.finditer(r"'([^']+)' ([<>]?\d+)%", s[s.find('Forced choice'):s.find('It sounds')] if 'Forced choice' in s else ''))


def main():
    rep = json.load(open(os.path.join(MIX, 'mix_report.json')))
    mix, music = os.path.join(MIX, 'mix.wav'), os.path.join(MIX, 'mix_stems', 'music.flac')
    gm = json.load(open(os.path.join(ROOT, 'audio', 'score', 'score_gm.json'))); jobs = []
    stops = [(s_['cut'], s_['resume']) for s_ in gm['stops']]
    for sec in gm['sections']:
        name, a, b = sec['name'], sec['t0'] + 0.5, sec['t1'] - 0.5
        for c, r in stops:                                   # the longest stretch of the section outside its stop-downs
            if c < b and r > a: a, b = (a, c) if c - a >= b - r else (r, b)
        if b - a < 6: continue
        want = SECTION_WANT.get(name, SECTION_WANT.get(name.split()[0], LIGHT))
        jobs.append({'key': f"score {name} {a:.1f}-{b:.1f}", 'op': 'match', 'path': music, 'start': a, 'end': b,
                     'query': want, 'alts': SECTION_NOT})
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
    # each chapter (the cue sheet's sequences) as a whole, on the mix
    cs = json.load(open(os.path.join(ROOT, rep.get('cuesheet', 'out/cuesheet.json'))))
    for sq in cs['seqs']:
        a, b = float(sq['start']), min(float(sq['end']), float(cs.get('narration_end') or T))
        if b - a >= 4:
            jobs.append({'key': f"chapter {sq['id']} {sq['title']} {a:.1f}-{b:.1f}", 'op': 'match', 'path': mix, 'start': a, 'end': b,
                         'query': VOICE_Q, 'alts': VOICE_ALTS})
    for fxe in KEY_FX:
        names, q, pre, post = fxe[:4]; files = fxe[4] if len(fxe) > 4 else None
        for c in rep['effects']['cues']:
            if c['cue'] in names and (files is None or c['file'] in files):
                a0, b0 = c['placed_t'] - pre, c['placed_t'] + post
                # a fair forced choice names everything in the window: under the score, 'talking over music, with X' against
                # 'talking over music' (and a bell chime, the board's own sting); in a stop-down, talking with X or alone
                in_stop = sum(max(0.0, min(b0, r) - max(a0, c_)) for c_, r in stops) > 0.5 * (b0 - a0)
                bed = 'a person talking' if in_stop else 'a person talking over music'
                alts = [bed + ' with no other sound' if in_stop else bed] + ([] if in_stop else [bed + ', with a bell chime'])
                jobs.append({'key': f"effect: {c['cue']} ({c['file']}) {a0:.1f}-{b0:.1f}, heard {c['heard_re_voice_db']} dB", 'op': 'match', 'path': mix,
                             'start': a0, 'end': b0, 'query': f'{bed}, with {q}', 'alts': alts})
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
    json.dump(out, open(os.path.join(MIX, 'mix_listen.json'), 'w'), indent=1)
    print('wrote', os.path.relpath(os.path.join(MIX, 'mix_listen.json'), ROOT))


if __name__ == '__main__':
    main()
