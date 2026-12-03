"""Listen to every foley sound with earshot: does it read as itself, against the things it could be mistaken for?

  /home/user/leonxlnx/earshot/.venv/bin/python tools/sfx_check.py [names...]   -> audio/sfx/check.json

Pass rule (the game tools'): the description beats every alternative in the forced choice and is z >= 3, or it holds
>= 60 % of the choice and twice the best alternative. A fail is evidence, not a veto: the ear decides (README).
Where a sound has variants (lid_slam_a/b/c) they are ranked and the best is noted.
"""
import json, os, sys
from earshot import api

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = os.path.join(ROOT, 'audio', 'sfx')

CHECKS = {   # prefix -> (description, alternatives)
    'copier_pass': ('a photocopier making a copy, a machine whirring', ['a vacuum cleaner', 'a car engine', 'an electric drill', 'a printer printing']),
    'lid_slam': ('a lid slammed shut, a plastic and metal thunk', ['a car door slammed', 'a wooden door slammed', 'a book closing', 'a punch']),
    'paper_slide': ('a sheet of paper sliding across a desk', ['a whoosh', 'a page turning', 'a cloth swipe']),
    'scissors': ('scissors cutting paper', ['a camera shutter click', 'a stapler', 'a metal click']),
    'paper_tear': ('paper being torn', ['velcro being ripped', 'a zipper', 'fabric tearing']),
    'paper_rip': ('paper being torn', ['velcro being ripped', 'a zipper', 'fabric tearing']),
    'tape_rip': ('sticky tape ripped off a roll', ['paper being torn', 'velcro being ripped', 'a zipper']),
    'tape_roll': ('sticky tape ripped off a roll', ['paper being torn', 'velcro being ripped', 'a zipper']),
    'stamp': ('a rubber stamp thumped down on paper on a desk', ['a knock on a door', 'a kick drum', 'a punch']),
    'marker': ('a marker pen squeaking on a whiteboard', ['a squeaky door hinge', 'a bird chirping', 'a balloon squeak']),
    'type_key': ('a typewriter key struck', ['a computer keyboard key', 'a mouse click', 'a stapler']),
    'type_run': ('typing on an old typewriter', ['typing on a computer keyboard', 'rain on a roof', 'a clock ticking']),
    'type_return': ('a typewriter carriage return with a bell ding', ['a doorbell', 'a bicycle bell', 'a cash register', 'a zipper']),
    'cassette_play': ('the button of a cassette player pressed, a mechanical click', ['a gunshot', 'a door knock', 'a camera shutter']),
    'cassette_stop': ('the button of a cassette player pressed, a mechanical click', ['a gunshot', 'a door knock', 'a camera shutter']),
    'tape_stop': ('a tape stop, music slowing down to a halt', ['a record scratch', 'a power down', 'rock music']),
    'tape_start': ('a tape speeding up, music spinning up to speed', ['a record scratch', 'a whoosh', 'rock music']),
    'crackle_bed': ('vinyl record crackle', ['rain', 'a crackling fire', 'frying food']),
    'static': ('a burst of radio static', ['white noise', 'rain', 'a hiss of steam', 'a crackling fire']),
}


def rule(m):
    alts = [a['p'] for a in m.get('alts', [])]; p = m.get('p_vs_alts') or 0; z = m.get('z') or 0
    best_alt = max(alts) if alts else 0
    return bool((p > best_alt and z >= 3) or (p >= 0.6 and p >= 2 * best_alt))


def main():
    only = sys.argv[1:]
    plan = json.load(open(os.path.join(D, 'plan.json')))
    out_p = os.path.join(D, 'check.json')
    out = json.load(open(out_p)) if os.path.exists(out_p) else {}
    for name in sorted(plan):
        if only and not any(name.startswith(o) for o in only): continue
        key = next((k for k in CHECKS if name.startswith(k)), None)
        if not key: continue
        q, alts = CHECKS[key]
        m = api.match(os.path.join(ROOT, plan[name]['file']), q, alts=alts)
        e = {'query': q, 'p': m.get('p_vs_alts'), 'z': m.get('z'), 'verdict': m.get('verdict'),
             'alts': {a['query']: a['p'] for a in m.get('alts', [])}, 'pass': rule(m),
             'sounds_like': [c['term'] for c in (m.get('closest_vocab') or [])[:3]]}
        out[name] = e
        ba = max(e['alts'].items(), key=lambda kv: kv[1])
        print(f"{name:16s} {'PASS' if e['pass'] else 'fail'}  {100 * (e['p'] or 0):5.1f} %  z {e['z']:+.1f}  best alt {ba[0]} {100 * ba[1]:.1f} %  ~ {', '.join(e['sounds_like'])}", flush=True)
    json.dump(dict(sorted(out.items())), open(out_p, 'w'), indent=1)


if __name__ == '__main__':
    main()
