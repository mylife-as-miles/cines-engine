"""Listen to the foley with earshot: does each sound read as itself, against what it could be mistaken for?

  /home/user/leonxlnx/earshot/.venv/bin/python tools/sfx_check.py cand [names...]   -> audio/sfx/check_candidates.json
  /home/user/leonxlnx/earshot/.venv/bin/python tools/sfx_check.py final [names...]  -> audio/sfx/check.json

Adapted from claude-youtube/zine-test/tools/sfx_check.py. Pass rule (the game tools'): the description beats every
alternative in the forced choice and is z >= 3, or it holds >= 60 % of the choice and twice the best alternative. A fail
is evidence, not a veto: the ear decides (README). With `cand`, each sound's candidates are ranked: passing first, then
by their share of the forced choice; the ranking is what audio/sfx/choice.json was written from.
"""
import json, os, sys
from earshot import api

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = os.path.join(ROOT, 'audio', 'sfx'); GEN = os.path.join(ROOT, 'audio', 'gen')

CHECKS = {   # prefix -> (description, alternatives)
    'needle': ('a sewing needle piercing tight fabric, a tiny soft pop', ['a knife chopping on a board', 'a mouse click', 'a finger snap', 'a drop of water falling']),
    'thread_draw': ('a thread pulled through fabric, a soft zipping rasp', ['a jacket zipper', 'a whoosh of air', 'paper tearing', 'a balloon squeak']),
    'stitch_run': ('hand sewing: a needle and thread stitching through fabric', ['footsteps on grass', 'typing on a keyboard', 'paper rustling', 'a stick swung through the air']),
    'snip': ('small scissors snipping a thread', ['a camera shutter click', 'a stapler', 'a light switch', 'a finger snap']),
    'hoop_tighten': ('a small screw turned tight on a wooden embroidery hoop, creaks and clicks', ['a door creaking', 'a ratchet wrench', 'a clock ticking', 'a balloon squeak']),
    'thimble': ('a metal thimble tapped, a small bright metallic tick', ['a glass tapped', 'a coin dropped', 'a bell ringing', 'a wooden knock']),
    'button_drop': ('a small button dropped on a table, bouncing', ['coins dropping', 'dominoes falling', 'a ping pong ball bouncing', 'dice thrown on a table']),
    'rustle': ('cloth rustling, soft fabric moving', ['paper rustling', 'wind blowing', 'leaves rustling', 'a whoosh']),
    'step': ('footsteps, someone walking softly', ['a heartbeat', 'a knock on a door', 'a clock ticking', 'a drum beat']),
    'bird': ('a small bird chirping', ['a squeaky toy', 'a balloon squeak', 'a whistle', 'a squeaky door']),
    'steam': ('steam rising from a hot cup, a soft hiss', ['a spray can', 'wind', 'a breath', 'white noise', 'a snake hissing']),
    'tick': ('a clock ticking', ['a finger snap', 'a typewriter key', 'footsteps', 'a woodpecker']),
    'chime': ('a music box chime', ['a doorbell', 'a phone notification', 'a bicycle bell', 'a microwave beep']),
}


def rule(m):
    alts = [a['p'] for a in m.get('alts', [])]; p = m.get('p_vs_alts') or 0; z = m.get('z') or 0
    best_alt = max(alts) if alts else 0
    return bool((p > best_alt and z >= 3) or (p >= 0.6 and p >= 2 * best_alt))


def check(path, key):
    q, alts = CHECKS[key]
    m = api.match(path, q, alts=alts)
    return {'query': q, 'p': round(m.get('p_vs_alts') or 0, 3), 'z': round(m.get('z') or 0, 2), 'verdict': m.get('verdict'),
            'alts': {a['query']: round(a['p'], 3) for a in m.get('alts', [])}, 'pass': rule(m),
            'sounds_like': [c['term'] for c in (m.get('closest_vocab') or [])[:3]]}


def line(name, e):
    ba = max(e['alts'].items(), key=lambda kv: kv[1])
    return (f"{name:28s} {'PASS' if e['pass'] else 'fail'}  {100 * e['p']:5.1f} %  z {e['z']:+.1f}  best alt {ba[0]} {100 * ba[1]:.0f} %"
            f"  ~ {', '.join(e['sounds_like'])}")


def main():
    a = sys.argv[1:]; mode = a[0] if a else 'final'; only = a[1:]
    want = lambda n: not only or any(n.startswith(o) for o in only)
    keyof = lambda n: next((k for k in CHECKS if n.startswith(k)), None)
    if mode == 'cand':
        cand = json.load(open(os.path.join(GEN, 'cand_plan.json')))
        out_p = os.path.join(D, 'check_candidates.json'); out = json.load(open(out_p)) if os.path.exists(out_p) else {}
        for name in sorted(cand):
            key = keyof(name)
            if not key or not want(name): continue
            res = {v: check(os.path.join(ROOT, e['file']), key) for v, e in cand[name].items()}
            order = sorted(res, key=lambda v: (not res[v]['pass'], -res[v]['p'], -res[v]['z']))
            out[name] = {'ranking': order, 'candidates': res}
            for v in order: print(line(f'{name}__{v}', res[v]), flush=True)
            print()
        json.dump(dict(sorted(out.items())), open(out_p, 'w'), indent=1)
    else:
        plan = json.load(open(os.path.join(D, 'plan.json')))
        out_p = os.path.join(D, 'check.json'); out = json.load(open(out_p)) if os.path.exists(out_p) else {}
        for name in sorted(plan):
            key = keyof(name)
            if not key or not want(name): continue
            out[name] = check(os.path.join(ROOT, plan[name]['file']), key)
            print(line(name, out[name]), flush=True)
        json.dump(dict(sorted(out.items())), open(out_p, 'w'), indent=1)


if __name__ == '__main__':
    main()
