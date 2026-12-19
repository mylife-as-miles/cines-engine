#!/usr/bin/env python3
"""Listen to every sound the mix uses, with earshot (CLAP forced choice), and write audio/check.json.

    /root/leonxlnx/earshot/.venv/bin/python -I audio/check_sounds.py [WORKDIR [NAME ...]]

Each cut is tested alone, as the mix plays it, after 0.25 s of silence (an abrupt start is heard as a metallic hit,
sound.md section 13). The pass rule is sfx_make's: the description beats every alternative and is strong (z >= 3),
or holds 60 % of the choice and twice the best alternative. A fail is evidence for a person's ears, not a veto.
The wind bed is tested as 12 s from the film's own bed (wind + grass + city); the knocks also as the pairs the film plays.
"""
import json, os, sys, tempfile
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_mix as B  # noqa: E402

K = {   # sound: (what it should be, what it might be mistaken for)
    'knock': ('a muffled knock on a thick steel door', ['a footstep on mud', 'a punch', 'a drum hit']),
    'tap': ('a knuckle tapping on metal', ['a footstep', 'a clock tick', 'a drop of water']),
    'foot': ('a heavy footstep in wet mud', ['a punch', 'a door knock', 'a splash in water']),
    'mud': ('a hand squelching in wet mud', ['a footstep', 'someone eating', 'water splashing']),
    'whoosh': ('a fast whoosh of air', ['wind', 'a car passing', 'a breath']),
    'punch': ('a hard punch to the face', ['a gunshot', 'a door slam', 'a hand clap']),
    'kick': ('a heavy blow to a body, a dull thud', ['a door slam', 'a bass drum', 'a footstep']),
    'skid': ('a body sliding through wet mud', ['rain', 'a car tyre skidding', 'water splashing']),
    'stab': ('a blade stabbing into a body', ['a punch', 'a door knock', 'a footstep']),
    'squelch': ('a slow wet squelchy creak', ['a door creaking', 'a stomach gurgling', 'a frog croaking']),
    'drag': ('shoes dragging through mud', ['footsteps on gravel', 'rain', 'a broom sweeping']),
    'bone': ('a bone cracking', ['a twig snapping', 'a gunshot', 'a door knock']),
    'land': ('a body falling hard into mud', ['an explosion', 'a door slam', 'a splash into water']),
    'clods': ('mud clods falling and pattering on the ground', ['rain on a roof', 'applause', 'frying']),
    'tram': ('a distant train passing', ['wind', 'an airplane overhead', 'traffic noise']),
    'pebbles': ('small pebbles clicking together', ['a clock ticking', 'a typewriter', 'a lighter flicked']),
    'blast': ('an explosion of earth and mud', ['thunder', 'a wave crashing', 'a gunshot']),
    'tear': ('flesh tearing wetly', ['cloth tearing', 'paper ripping', 'a zipper']),
    'tip': ('a pointed leg tapping into mud', ['a footstep', 'a knock on wood', 'a drop of water']),
    'creak': ('insect legs creaking', ['a door creaking', 'a frog croaking', 'a squeaky toy']),
    'breath': ('a person gasping for breath', ['wind', 'a sigh', 'a snore']),
    'whip': ('a whip lashing through the air', ['wind gusting', 'a car passing', 'a sword swung']),
    'fence': ('a metal fence screeching and tearing', ['a car crash', 'a train braking', 'a person screaming']),
    'pop': ('a bone popping', ['a knuckle cracking', 'a cork popping', 'a mouse click']),
    'drip': ('a drop of liquid dripping', ['a tap on wood', 'a click', 'a footstep']),
    'slime': ('thick slime stretching and squelching', ['a door creaking', 'a stomach gurgling', 'rain']),
    'orbs': ('slimy blobs squelching', ['boiling water', 'rain', 'a stomach gurgling']),
    'sub': ('a deep low boom', ['thunder', 'a car engine', 'a bass note']),
    'wind': ('wind blowing across an open field', ['white noise hiss', 'a waterfall', 'traffic noise']),
    'knocks': ('knocking on a thick steel door, two knocks', ['a footstep on mud', 'a punch', 'a drum hit']),
}
PAIRS = {   # the knocks play in pairs; one knock alone is heard as a drum hit, so the pair is tested as the film plays it
    '_knocks_A6': (('knock1', 0.0, -9), ('knock2', 0.37, -10)),
    '_knocks_A38': (('knock3', 0.0, -14), ('knock4', 0.60, -15)),
}
KIND = {
    'knock1': 'knock', 'knock2': 'knock', 'knock3': 'knock', 'knock4': 'knock', 'tap1': 'tap', 'tap2': 'tap',
    'foot1': 'foot', 'foot2': 'foot', 'mud_press': 'mud', 'mud_give': 'mud', 'mud_push': 'mud', 'mud_rise': 'mud',
    'land_hand': 'mud', 'whoosh_fist': 'whoosh', 'whoosh_kick': 'whoosh', 'whoosh_fling': 'whoosh',
    'punch': 'punch', 'hit_crack': 'punch', 'kick': 'kick', 'hit_body': 'kick', 'land_hip': 'foot',
    'skid': 'skid', 'plough': 'skid', 'stab': 'stab', 'pull': 'squelch', 'knot': 'squelch', 'jerk1': 'squelch',
    'jerk2': 'squelch', 'jerk3': 'squelch', 'creak_coil': 'squelch', 'oil_creak': 'squelch', 'heel_drag': 'drag',
    'neck': 'bone', 'land': 'land', 'mud_rain_a': 'clods', 'clods1': 'clods', 'clods2': 'clods', 'tram': 'tram',
    'pebbles': 'pebbles', 'blast': 'blast', 'tear': 'tear', 'stitches': 'tear', 'tip1': 'tip', 'tip2': 'tip',
    'tip3': 'tip', 'tip4': 'tip', 'hooks': 'tip', 'step1': 'tip', 'step2': 'tip', 'step3': 'tip',
    'creak_lift': 'creak', 'creak_rise': 'creak', 'creak_turn': 'creak', 'breath': 'breath', 'whip': 'whip',
    'fence': 'fence', 'pop1': 'pop', 'pop2': 'pop', 'drip': 'drip', 'drip2': 'drip', 'oil_stretch': 'slime',
    'spear': 'slime', 'orbs': 'orbs', 'cleaver': 'orbs', 'blast_sub': 'sub', 'hit_thump': 'sub',
}


def main():
    import torch
    torch.set_num_threads(int(os.environ.get('EARSHOT_THREADS', '2')))
    from earshot import api
    work = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()
    os.makedirs(work, exist_ok=True)
    js = os.path.join(HERE, 'check.json')
    names = sys.argv[2:] or list(KIND) + list(PAIRS) + ['_wind']       # names after WORKDIR: test only those, keep the rest
    out = json.load(open(js)) if sys.argv[2:] and os.path.exists(js) else {}
    for name in names:
        if name == '_wind':
            n = 12 * B.SR
            y = (B.wind_bed(n) * B.lin(B.LEVELS['wind']) + B.grass_bed(n) * B.lin(B.LEVELS['grass']) +
                 B.city_bed(n) * B.lin(B.LEVELS['city']))
            y = B.fade(y, 0.25, 0.25)
            kind = 'wind'
        elif name in PAIRS:
            y = np.zeros((int(1.2 * B.SR), 2))
            for nm, t, g in PAIRS[name]:
                z = B.stereo(B.sound(nm))
                y[int(t * B.SR):int(t * B.SR) + len(z)] += z[:len(y) - int(t * B.SR)] * B.lin(g + 9)
            kind = 'knocks'
        else:
            y = B.sound(name)
            kind = KIND[name]
        y = np.concatenate([np.zeros((int(0.25 * B.SR), 2)), B.stereo(y)])
        p = os.path.join(work, f'{name}.wav')
        sf.write(p, y, B.SR, subtype='PCM_24')
        text, alts = K[kind]
        r = api.match(p, text, alts=alts)
        os.remove(p)
        pa = r.get('p_vs_alts') or 0.0
        ap = [x['p'] for x in r.get('alts', [])]
        ok = (all(pa > q for q in ap) and r['z'] >= 3) or (pa >= 0.6 and pa >= 2 * max(ap or [0]))
        out[name] = {'query': text, 'z': round(float(r['z']), 2), 'verdict': r['verdict'], 'p': pa,
                     'alts': {x['query']: x['p'] for x in r.get('alts', [])},
                     'sounds_like': [x['term'] for x in r.get('closest_vocab', [])][:3], 'pass': bool(ok)}
        print(f"{name:13s} {'PASS' if ok else 'fail'}  z {r['z']:5.2f} {r['verdict']:9s} p {pa:.2f}  "
              f"alts {out[name]['alts']}  like {out[name]['sounds_like']}", flush=True)
    out = {k: out[k] for k in list(KIND) + list(PAIRS) + ['_wind'] if k in out}
    with open(js, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False, default=str)


if __name__ == '__main__':
    main()
