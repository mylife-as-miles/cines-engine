"""Audition sfx-kit candidates for each graphics moment with earshot (one process, models loaded once).

For each moment: earshot match of every candidate against the moment's description and realistic alternatives
(z, verdict, forced choice), the AudioSet tagger's labels (speech / music flags), and the house pass rule
(sound.md 4). Writes kit_check.json next to this script.
"""
import json, os, sys, time
from earshot import api

KIT = '/home/user/wyzowl/sfx-kit'
SFX = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/audio/sfx'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit_check.json')
S = {s['id']: s for s in json.load(open(os.path.join(KIT, 'sounds.json')))['sounds']}
SPEECHY = ('Speech', 'Male speech, man speaking', 'Female speech, woman speaking', 'Conversation', 'Narration, monologue',
           'Babbling', 'Chatter', 'Crowd', 'Hubbub, speech noise, speech babble', 'Singing', 'Choir', 'Child speech, kid speaking',
           'Whispering', 'Speech synthesizer')

MOMENTS = {
    'typing': ('a single soft key press on a laptop keyboard', ['a mouse click', 'a typewriter key', 'a finger snap', 'a clock tick'],
               ['keyboard-letter-soft', 'keyboard-letter-medium', 'keyboard-space-soft', 'keyboard-return-soft']),
    'mail': ('a soft muted chime of an email arriving', ['a cartoon bubble pop', 'a doorbell', 'a success jingle', 'a phone ringing'],
             ['notification-message-in-soft', 'notification-attention-clear', 'tone-ding-low', 'digital-blip-subtle', 'sfx:sfx_mail_chime']),
    'marker': ('a felt marker squeaking across paper', ['a pencil writing', 'an eraser rubbing', 'a zipper', 'a whoosh'],
               ['writing-highlighter', 'writing-marker-draw', 'writing-pen-draw']),
    'card': ('a contactless card payment beep at a till', ['a cash register', 'a phone notification', 'a microwave beep', 'a doorbell'],
             ['money-card-tap']),
    'yes_hit': ('a soft low muffled thud', ['a door slam', 'a bass drum hit', 'a gunshot', 'thunder'],
                ['impact-heavy-soft', 'impact-deep-soft', 'boom-hit-soft', 'bass-sub-drop-short', 'impact-medium-soft']),
    'title': ('a deep cinematic boom in a large hall', ['thunder', 'an explosion', 'a bass drum', 'a door slam'],
              ['boom-hit-soft', 'boom-hit-medium', 'boom-drop-soft', 'impact-deep-soft', 'cinematic-drum-big']),
    'counter': ('a quiet mechanical tick of a counter', ['a clock tick', 'a mouse click', 'a finger snap', 'a water drop'],
                ['data-tick', 'click-latch-soft', 'mechanical-switch-light', 'impact-light-hard', 'click-toggle-soft']),
    'seam_pull': ('air being drawn in, a soft reverse whoosh', ['a wind gust', 'a car passing', 'someone breathing in', 'a jet engine'],
                  ['reverse-whoosh-short-soft', 'reverse-whoosh-medium-soft', 'reverse-whoosh-long-soft']),
    'seam_click': ('a low dry click', ['a metallic ting', 'a finger snap', 'a mouse click', 'a glass clink'],
                   ['mechanical-latch-light', 'click-latch-soft', 'impact-light-firm', 'foley-card-touch', 'sfx:sfx_seam_click']),
    'clock': ('a wall clock ticking in a quiet room', ['a metronome', 'footsteps', 'a dripping tap', 'a typewriter'],
              ['time-clock', 'sfx:sfx_clock_tick']),
    'cell_lock': ('a heavy door lock bolt clunking shut', ['a gunshot', 'a drawer closing', 'a hammer hit', 'a car door'],
                  ['mechanical-lock-heavy', 'mechanical-latch-heavy']),
}


def path_of(c):
    if c.startswith('sfx:'):
        return os.path.join(SFX, c[4:] + '.flac')
    return os.path.join(KIT, S[c]['file'])


def passes(m):
    alts = m.get('alts') or []
    p = m.get('p_vs_alts') or 0
    best = max([a.get('p', 0) for a in alts] or [0])
    return (p > best and m['z'] >= 3) or (p >= 0.6 and p >= 2 * best)


def labels(d):
    for key in ('audioset', 'labels', 'audioset_labels', 'tags_audioset'):
        v = d.get(key)
        if v:
            out = []
            for it in v:
                if isinstance(it, dict):
                    out.append((it.get('label') or it.get('name'), float(it.get('p') or it.get('prob') or it.get('score') or 0)))
                elif isinstance(it, (list, tuple)):
                    out.append((it[0], float(it[1])))
            return out
    return []


res = json.load(open(OUT)) if os.path.exists(OUT) else {}
only = sys.argv[1:]
for mid, (check, alts, cands) in MOMENTS.items():
    if only and mid not in only:
        continue
    for c in cands:
        key = f'{mid}/{c}'
        if key in res:
            continue
        t0 = time.time()
        p = path_of(c)
        m = api.match(p, check, alts=alts)
        d = api.describe(p, top=6)
        labs = labels(d)
        speech = max([pr for lb, pr in labs if lb in SPEECHY] or [0.0])
        res[key] = {'file': p, 'check': check, 'z': round(float(m['z']), 2), 'verdict': m['verdict'],
                    'p_vs_alts': round(float(m.get('p_vs_alts') or 0), 3),
                    'alts': [{'query': a['query'], 'p': round(float(a.get('p', 0)), 3)} for a in (m.get('alts') or [])],
                    'closest': [f"{x['term']} (z {x['z']:+.1f})" for x in m.get('closest_vocab', [])[:3]],
                    'audioset': [f'{lb} {pr:.2f}' for lb, pr in labs[:4]], 'speech_p': round(speech, 2), 'pass': passes(m)}
        r = res[key]
        print(f"{key}: z {r['z']:+.2f} {r['verdict']}, choice {r['p_vs_alts']:.0%}, pass {r['pass']}, speech {r['speech_p']:.2f}, "
              f"tags {r['audioset'][:3]}, closest {r['closest'][:2]} ({time.time() - t0:.0f} s)", flush=True)
        json.dump(res, open(OUT, 'w'), indent=1)
