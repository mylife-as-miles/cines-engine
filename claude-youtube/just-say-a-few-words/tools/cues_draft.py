"""Write audio/cues_draft.json: POV: Someone Says Just Say a Few Words's beds and cues on the narration clock, drafted
from design/SEQUENCES.md under the episode's fixed cue names (design/TEAM.md) and the Engine's (film/fewwords.js:
clock_card, the clock_tick bed, stamp and whoosh for the clock's PAUSE badge and exit), anchored to spoken words
(audio/vo/words.json), so the mix can be built while out/cuesheet.json is missing or stale. (Monday's tool, re-written.)

  python3 tools/cues_draft.py          -> audio/cues_draft.json (the same shape as out/cuesheet.json)
  uv run tools/build_mix.py --sheet audio/cues_draft.json

The shape is the engine's cue-sheet dump (tools/cuesheet.js): {total, seqs:[{id,title,start,end}], beds:[{seq,name,t0,t1,p}],
cues:[{seq,name,t,x,word,p}], silences:[{seq,t0,t1}], ducks:[]}, in global seconds; x is the source across the frame (0 left,
0.5 centre, 1 right). Every time is a phrase looked up in words.json near the time the plan gives (so a re-timed take
re-times the draft), plus an offset in seconds. The music is the score composed in code, played whole (the sound map's
beds.music); the silences are the score's own stop-downs (audio/score/score_gm.json), which the Engine marks with
S.silence on the same words.

THE CLOCK (the running gag): every time it appears it swings in on its cable (clock_card), and while it runs the tick bed
plays under it (clock_tick, a 4 s loop of eight ticks, first tick at the bed's start); at 0:00 a soft bell (bell, which
the sound map turns into clock_bell on "zero seconds").
"""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(ROOT, 'audio', 'vo', 'words.json')))['words']
NORM = [re.sub(r"[^a-z0-9']", '', w['w'].lower()) for w in W]
NARR = os.path.join(ROOT, 'out', 'vo', 'narration.wav')
END = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', NARR]))  # 206.98 s
TOTAL = round(END + 8.0, 2)                           # the 8 s end screen: 214.98 s
SEQS = [('Q01', 'The MC says your name'), ('Q02', 'The walk to the mic'), ('Q03', 'Mistake one: copying'),
        ('Q04', 'Mistake two: a few words'), ('Q05', 'A quick pause'), ('Q06', 'Mistake three: the life story'),
        ('Q07', 'The rescue plan'), ('Q08', 'How it sounds'), ('Q09', 'Back to the wedding'), ('Q10', 'Tell me'),
        ('End', 'End screen')]
CLOCK_X = 0.5                                          # the clock card hangs centre frame


def at(phrase, near, off=0.0):
    """t0 of the first word of `phrase` (words.json, punctuation ignored), the occurrence nearest `near`, plus off"""
    p = [re.sub(r"[^a-z0-9']", '', x.lower()) for x in phrase.split()]
    hits = [i for i in range(len(W) - len(p) + 1) if NORM[i:i + len(p)] == p]
    if not hits: raise SystemExit(f'phrase not found: {phrase!r}')
    i = min(hits, key=lambda i: abs(W[i]['t0'] - near))
    if abs(W[i]['t0'] - near) > 4: raise SystemExit(f'{phrase!r} is at {W[i]["t0"]}, not near {near}')
    return round(W[i]['t0'] + off, 3)


def last(phrase, near, off=0.0):
    """t0 of the last word of `phrase`, the occurrence nearest `near`, plus off. A cue meant for the breath after a line
    sits here with p.after_speech: the mix moves it to where the narration's envelope stops (words.json's t1 is only the
    next word's t0, so it cannot say where a word ends)"""
    p = [re.sub(r"[^a-z0-9']", '', x.lower()) for x in phrase.split()]
    hits = [i for i in range(len(W) - len(p) + 1) if NORM[i:i + len(p)] == p]
    if not hits: raise SystemExit(f'phrase not found: {phrase!r}')
    i = min(hits, key=lambda i: abs(W[i]['t0'] - near))
    if abs(W[i]['t0'] - near) > 4: raise SystemExit(f'{phrase!r} is at {W[i]["t0"]}, not near {near}')
    return round(W[i + len(p) - 1]['t0'] + off, 3)


def main():
    st = {'Q01': 0.0, 'Q02': at('Three minutes', 23.7), 'Q03': at('Mistake 1', 54.22), 'Q04': at('Mistake 2', 69.54),
          'Q05': at('Quick pause', 78.32), 'Q06': at('One minute 30', 88.24), 'Q07': at('Okay pause the clock', 117.74),
          'Q08': at('Let me show you', 150.5), 'Q09': at('Back to the wedding', 179.02), 'Q10': at('Now tell me', 197.26),
          'End': round(END, 3)}
    order = [s[0] for s in SEQS]
    seqs = [{'id': sid, 'title': title, 'start': st[sid], 'end': (st[order[k + 1]] if k + 1 < len(order) else TOTAL)}
            for k, (sid, title) in enumerate(SEQS)]
    seq_of = lambda t: [s['id'] for s in seqs if s['start'] <= t + 1e-6][-1]
    B, C = [], []
    def bed(name, t0, t1, p=None): B.append({'seq': seq_of(t0), 'name': name, 't0': round(t0, 3), 't1': round(t1, 3), 'p': p or {}})
    def add(name, t, x=None, **p): C.append((name, round(t, 3), x, p))

    # ---- the music: the code score, whole (the sound map plays out/score.wav from 0 s to the end) ----
    bed('music', 0.0, TOTAL, {'mood': 'the score composed in code (audio/score/SCORE.md), played whole'})

    # ---- THE CLOCK: its entrance, its tick bed while it runs, its PAUSE badge and its bell ----
    def clock(t0, run=None, pause=None, bell=None, pause_after=None):
        add('clock_card', t0, CLOCK_X, what='THE CLOCK swings in on its cable')
        if run: bed('clock_tick', run[0], run[1], {'what': 'the clock ticking while it runs'})
        if pause is not None: add('stamp', pause, CLOCK_X + 0.08, what='the PAUSE badge slams on, the clock freezes',
                                  **({'after_speech': pause_after} if pause_after else {}))
        if bell is not None: add('bell', bell, CLOCK_X, after_speech=0.9, what='0:00, a soft bell')
    clock(at('You have three minutes', 11.28), run=(at('now', 13.56), at('You will see', 15.6)))          # 3:00, "starts now"
    clock(at('Three minutes', 23.7), run=(at('minutes', 23.92, 0.1), at('You stand up', 24.78)))          # 3:00 running
    clock(at('Two minutes 30', 40.42), run=(at('30', 40.82), at('you are holding', 41.68)))               # 2:30
    clock(at('Quick pause', 78.32), pause=at('pause', 78.5))                                               # PAUSED
    clock(at('back to the clock', 86.44), run=(at('clock', 86.98, 0.3), at('Mistake 3', 89.7)))           # running again, into 1:30
    clock(at('Okay pause the clock', 117.74), pause=last('pause the clock', 118.42), pause_after=0.9)               # PAUSED, frozen
    clock(at('Back to the wedding', 179.02), run=(at('the wedding', 179.46), at('zero seconds', 180.38, 0.3)),
          bell=last('zero seconds', 180.38))                                                       # running out: 0:00, the bell

    # ---- Q01 The MC says your name ----
    add('spotlight', at('name', 7.46), 0.62, what='a spotlight swings onto you mid-chew')
    add('whoosh', at('say a few words', 9.34), 0.5, what='every head at your table turns')
    add('stamp', at('panic', 16.2), 0.5, what='the PANIC label on your face')
    for k in range(3): add('pop', at('mistakes', 17.16, 0.14 * k), 0.35 + 0.15 * k, what='three red MISTAKE cards fan out')
    add('ding', at('rescue plan', 19.4), 0.6, what='a life ring labelled RESCUE PLAN')

    # ---- Q02 The walk to the mic ----
    add('chair_scrape', at('stand up', 24.88), 0.45, what='you rise; the chair scrapes')
    add('wobble', at('legs forget', 25.92, 0.1), 0.5, what='your legs wobble like jelly')
    add('clap_crowd', at('Everyone claps', 28.38, 0.2), 0.5, what='everyone claps')
    add('clap_crowd', last('so loud', 30.38), 0.5, kind='loud', after_speech=0.9, what='giant clapping hands, sound rings, you flinch')
    add('stare_sting', last('staring at you', 32.44), 0.7, after_speech=0.9, what='the child at the front table, unblinking')
    add('swell', at('so far away', 34.92), 0.5, what='the aisle stretches, the mic stand shrinks into the distance')
    add('pop', at('40 kilometers', 38.4), 0.7, what='the sign: MIC 40 KM')
    add('mic_feedback', last('holding the microphone', 42.02), 0.5, after_speech=1.0, what='you grab the mic: it howls')
    add('pop', at("don't worry", 44.02), 0.6, what='the brain holds up a card')
    add('pop', at('then nothing', 49.26), 0.6, what="the brain's card is blank")
    add('tumbleweed', last('Silence', 50.44), 0.7, after_speech=0.9, what='Silence.: a tumbleweed rolls through')
    add('cricket', last('Silence', 50.44, 0.1), 0.3, after_speech=0.9, what='Silence.: a cricket')
    add('door_shut', last('left the building', 52.22), 0.75, after_speech=1.0, what='the brain walks out through an EXIT door; it swings shut')

    # ---- Q03 Mistake one: copying ----
    add('stamp', at('1', 54.38), 0.5, what='the MISTAKE 1 card')
    add('photocopier', at('Copying', 55.28), 0.6, what='a photocopier spitting out identical speeches')
    for k, (w, t) in enumerate([('four', 61.5), ('speakers', 61.8), ('already', 62.48), ('said that', 62.84)]):
        add('pop', at(w, t), 0.2 + 0.2 * k, what='an earlier speaker ticked (%d of 4)' % (k + 1))
    add('pop', at('fifth', 64.54), 0.55, what='a #5 tag on you')

    # ---- Q04 Mistake two: a few words ----
    add('stamp', at('2', 69.86), 0.5, what='the MISTAKE 2 card')
    add('pop', at('a few words means', 71.08), 0.5, what='the card: A FEW WORDS = 3')
    add('whoosh', at('does not', 74.18, 0.2), 0.5, what='the 3 crossed out; an endless scroll unrolls')

    # ---- Q05 A quick pause ----
    add('subscribe_press', at('subscribe', 82.38, 0.2), 0.6, what='the subscribe button pressed')
    add('bell', at('know when', 83.84), 0.65, what='a bell card with the life ring')

    # ---- Q06 Mistake three: the life story ----
    add('stamp', at('3', 89.96), 0.5, what='the MISTAKE 3 card')
    add('whoosh', at('the year 2009', 93.24), 0.5, what='a sepia flashback frame, 2009')
    add('clock_tick', at('his watch', 104.92), 0.3, what='Uncle taps his watch')
    add('phone_buzz', at('lights up', 106.56), 0.7, what="someone's phone glows under a table")

    # ---- Q07 The rescue plan ----
    add('ding', at('rescue plan', 120.18, 0.26), 0.5, what='the life ring')
    for k in range(3): add('pop', at('Three steps', 121.3, 0.2 * k), 0.3 + 0.2 * k, what='three step cards')
    add('pop', at('Step one', 124.2), 0.3, what='step card 1')
    add('clock_tick', at('10 seconds', 126.28), 0.7, what='a 0:10 timer')
    add('marker_squeak', at('this week', 128.56), 0.5, what='a calendar with this week ringed')
    add('pop', at('Step two', 132.54), 0.5, what='step card 2')
    add('bulb', at('teach you', 135.36), 0.5, what='a lightbulb')
    add('whoosh', at('10 points', 138.22, 0.2), 0.5, what='ten bullet points collapse into one')
    add('pop', at('Step three', 140.96), 0.7, what='step card 3')
    add('pop', at('by name', 142.62), 0.5, what='name tags')
    add('clap_crowd', at('the crowd wants', 146.08), 0.5, gain_db=-4, what='an applause meter at its peak')
    add('ding', last('whole secret', 148.64), 0.5, after_speech=0.9, what='a small key')

    # ---- Q08 How it sounds ----
    add('spotlight', at('Let me show', 150.5), 0.5, what='back at the mic, calm, the spotlight')
    add('splash', at('water', 155.98), 0.5, what='the phone drops into a sink')
    add('pop', at('one place', 162.48), 0.5, what='a phone holding all the icons')
    add('crowd_laugh', last('one backup', 166.7), 0.5, after_speech=0.9, gain_db=-5, what='the bride and groom laugh and lean together')
    add('clink', at('Congratulations', 168.46, 0.3), 0.55, what='you raise a glass')
    add('crowd_laugh', last('enjoy the rice', 169.94), 0.5, after_speech=0.9, what='the guests laugh; the rice steams')
    add('pop', at('50 words', 172.92), 0.4, what='a word counter: 48 WORDS')
    add('clock_tick', at('20 seconds', 174.52), 0.6, what='a stopwatch at 0:20')
    add('stamp', at('early', 177.34), 0.6, what='the EARLY badge')
    add('clap_crowd', last('ended early', 177.1), 0.5, after_speech=0.9, what='applause')

    # ---- Q09 Back to the wedding ----
    add('crowd_laugh', last('room laughs', 183.44), 0.5, after_speech=0.9, what='the room laughs')
    add('cheer', last('Someone cheers', 184.88), 0.35, after_speech=0.9, what='Uncle cheers')
    add('tiny_hello', at('waves at you', 186.52), 0.3, what='the child, now waving')
    add('heartbeat', at('heart pounding', 189.12), 0.5, what='you walk back, a heart thumping in your chest')
    add('chairs', at('sit', 190.18), 0.45, gain_db=-3, what='you sit')
    add('sparkle', at('cold', 193.2, 0.2), 0.5, what='no steam: a frost sparkle on the rice')
    add('ding', at('great', 195.34), 0.7, what='the bride gives you a thumbs-up across the hall')

    # ---- Q10 Tell me ----
    add('pop', at('Drop it below', 203.3), 0.5, what='a comment card drops in')
    add('whoosh', at('See you', 205.84), 0.4, what='into the end screen')

    cues = []
    for n, t, x, p in sorted(C, key=lambda c: c[1]):
        k = min(range(len(W)), key=lambda i: abs(W[i]['t0'] - t))
        cues.append({'t': t, 'name': n, 'seq': seq_of(t), 'x': x, 'word': W[k]['w'], 'word_t': W[k]['t0'], 'p': p})
    gm = json.load(open(os.path.join(ROOT, 'audio', 'score', 'score_gm.json')))
    silences = [{'seq': seq_of(s['cut']), 't0': s['cut'], 't1': s['resume'], 'line': s['line']} for s in gm['stops']]
    sheet = {'about': 'audio/cues_draft.json, written by tools/cues_draft.py from design/SEQUENCES.md under the fixed cue names, '
                      'used when out/cuesheet.json is missing',
             'total': TOTAL, 'narration_end': W[-1]['t1'], 'seqs': seqs, 'beds': B, 'cues': cues, 'silences': silences, 'ducks': []}
    json.dump(sheet, open(os.path.join(ROOT, 'audio', 'cues_draft.json'), 'w'), indent=1)
    names = {}
    for c in cues: names[c['name']] = names.get(c['name'], 0) + 1
    print(f"{TOTAL} s, {len(seqs)} seqs, {len(B)} beds, {len(silences)} silences, {len(cues)} cues -> audio/cues_draft.json")
    print('cues: ' + ' '.join(f'{k}({v})' for k, v in sorted(names.items())))


if __name__ == '__main__':
    main()
