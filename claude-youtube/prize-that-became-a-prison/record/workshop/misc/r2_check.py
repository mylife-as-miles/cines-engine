"""Round two: processed variants, several phrasings per job (keep the best reading, sound.md / earshot SKILL)."""
import json, os, glob, time
from earshot import api

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, 'r2_check.json')
SPEECHY = ('Speech', 'Male speech, man speaking', 'Female speech, woman speaking', 'Conversation', 'Narration, monologue',
           'Babbling', 'Chatter', 'Crowd', 'Hubbub, speech noise, speech babble', 'Singing', 'Choir', 'Whispering')
JOBS = {
    'mail_': (['a soft single notification ding', 'a muted bell note', 'a soft chime'],
              ['a success chime', 'a bubble pop', 'a doorbell', 'a phone ringing', 'a magic sparkle chime']),
    'clock_': (['a clock ticking', 'a wall clock ticking in a quiet room'], ['a metronome', 'a wooden block hit', 'footsteps', 'a dripping tap']),
    'roll_': (['a mechanical counter clicking over', 'a series of soft mechanical clicks', 'a ratchet clicking'],
              ['a clock ticking', 'bubbles popping', 'a keyboard typing', 'a beep']),
    'one_': (['a single soft mechanical click', 'a small dry tick'], ['a bubble pop', 'a beep', 'a finger snap', 'a water drop']),
    'click_': (['a small dry click', 'a quiet low click of a clasp closing', 'a latch clicking shut'],
               ['a metallic ting', 'a beep', 'a cork pop', 'a snare hit', 'a finger snap']),
    'yes_': (['a deep low thump', 'a soft low boom', 'a heavy thud'], ['a kick drum', 'a door slam', 'a gunshot', 'thunder']),
    'marker_': (['a marker pen squeaking on paper', 'a highlighter pen stroke on paper', 'a felt pen writing'],
                ['a whoosh', 'a zipper', 'an eraser rubbing', 'a pencil writing']),
    'door_': (['a heavy door closing and locking far down a corridor', 'a cell door slamming shut and locking', 'a distant door closing'],
              ['a gunshot far away', 'thunder', 'a car door', 'a drum hit']),
}


def labels(d):
    for key in ('audioset', 'labels', 'audioset_labels', 'tags_audioset'):
        v = d.get(key)
        if v:
            return [((it.get('label') or it.get('name')), float(it.get('p') or it.get('prob') or it.get('score') or 0)) if isinstance(it, dict)
                    else (it[0], float(it[1])) for it in v]
    return []


def passes(m):
    alts = m.get('alts') or []
    p = m.get('p_vs_alts') or 0
    best = max([a.get('p', 0) for a in alts] or [0])
    return (p > best and m['z'] >= 3) or (p >= 0.6 and p >= 2 * best)


res = json.load(open(OUT)) if os.path.exists(OUT) else {}
for f in sorted(glob.glob(os.path.join(D, 'r2', '*.wav'))):
    name = os.path.basename(f)[:-4]
    pre = next(k for k in JOBS if name.startswith(k))
    checks, alts = JOBS[pre]
    if name in res:
        continue
    t0 = time.time()
    d = api.describe(f, top=6)
    labs = labels(d)
    rows = []
    for q in checks:
        m = api.match(f, q, alts=alts)
        rows.append({'query': q, 'z': round(float(m['z']), 2), 'verdict': m['verdict'], 'p': round(float(m.get('p_vs_alts') or 0), 3),
                     'best_alt': max(((a['query'], round(float(a.get('p', 0)), 3)) for a in (m.get('alts') or [])), key=lambda a: a[1]),
                     'pass': passes(m), 'closest': [f"{x['term']} (z {x['z']:+.1f})" for x in m.get('closest_vocab', [])[:3]]})
    best = max(rows, key=lambda r: (r['pass'], r['z']))
    res[name] = {'best': best, 'all': rows, 'audioset': [f'{lb} {pr:.2f}' for lb, pr in labs[:5]],
                 'speech_p': round(max([pr for lb, pr in labs if lb in SPEECHY] or [0.0]), 2)}
    print(f"{name}: best '{best['query']}' z {best['z']:+.2f} {best['verdict']} choice {best['p']:.0%} pass {best['pass']} "
          f"(best alt {best['best_alt']}); tags {res[name]['audioset'][:3]}; speech {res[name]['speech_p']}; closest {best['closest'][:2]} "
          f"({time.time() - t0:.0f} s)", flush=True)
    json.dump(res, open(OUT, 'w'), indent=1)
