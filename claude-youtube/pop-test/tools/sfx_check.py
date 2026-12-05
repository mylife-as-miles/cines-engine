"""Listen to the foley with earshot: does each sound read as itself, against what it could be mistaken for?

  /home/user/leonxlnx/earshot/.venv/bin/python tools/sfx_check.py cand [names...]   -> audio/sfx/check_candidates.json
  /home/user/leonxlnx/earshot/.venv/bin/python tools/sfx_check.py final [names...]  -> audio/sfx/check.json

Adapted from claude-youtube/stitch-test/tools/sfx_check.py. Pass rule (the game tools'): the description beats every
alternative in the forced choice and is z >= 3, or it holds >= 60 % of the choice and twice the best alternative. A fail
is evidence, not a veto: the ear decides (audio/README.md). With `cand`, each sound's candidates are ranked: passing
first, then by their share of the forced choice; the ranking is what audio/sfx/choice.json was written from.
The crowd's "ohh" is also checked for words: AudioSet's speech labels must stay under 0.3 (`speech`). The fade steps
(round 3) must also keep a doorbell, a chime and a phone notification each under 10 % (`not_a_bell`).
"""
import json, os, sys
from earshot import api

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = os.path.join(ROOT, 'audio', 'sfx'); GEN = os.path.join(ROOT, 'audio', 'gen')
SPEECH = ('Speech', 'Male speech, man speaking', 'Female speech, woman speaking', 'Child speech, kid speaking', 'Conversation',
          'Narration, monologue', 'Babbling', 'Singing', 'Chant')

CHECKS = {   # prefix -> (description, alternatives)
    'roll': ('a skateboard rolling on the street', ['rain falling', 'a car passing', 'a train on rails', 'wind blowing', 'bacon frying']),
    'push': ('a skateboarder pushing off, a shoe scuffing on the street', ['a footstep', 'a broom sweeping', 'sandpaper rubbing', 'a whoosh of air']),
    'whoosh': ('a fast whoosh of air', ['a gust of wind', 'a car passing', 'a zipper', 'a snake hissing']),
    'exit': ('something whooshing fast out of sight', ['a gust of wind', 'a car passing', 'a jet plane', 'a zipper']),
    'drop_in': ('a whoosh of something dropping in fast', ['a gust of wind', 'a car passing', 'a jet plane', 'a zipper']),
    'tap': ('a sneaker stepping onto a skateboard deck, a small wooden tap', ['a door knock', 'a finger snap', 'a mouse click', 'a drum hit']),
    'ollie_pair': ('a skateboard ollie: the tail snapping, then the board landing', ['a snare drum played twice', 'a door slamming', 'a book dropped twice', 'hands clapping', 'a knock on a door']),
    'ollie': ('a skateboard ollie: the tail snapping on the ground', ['a snare drum hit', 'a door slamming', 'a gunshot', 'a hand clap', 'a book dropped']),
    'scatter_crisps': ('potato crisps scattering on the floor, little crunches', ['rain on a window', 'typing on a keyboard', 'a clock ticking', 'popcorn popping']),
    'land': ('a skateboard landing on the street, a clack and a thump', ['a door slamming', 'a snare drum hit', 'a book dropped', 'a punch']),
    'hum': ('an elevator humming as it moves', ['a refrigerator humming', 'an airplane cabin', 'wind blowing', 'a synthesizer drone']),
    'clunk': ('a lift jolting with a heavy metallic clunk', ['a car door closing', 'a drum hit', 'a gunshot', 'a door knock']),
    'scratch': ('a record scratch, a DJ scratching a vinyl record', ['a zipper', 'a squeaky door', 'a whoosh', 'a cat screeching']),
    'ohh': ('a small group of people gasping "ohh!" in surprise', ['people talking', 'a crowd cheering', 'a cow mooing', 'wind blowing', 'a choir singing']),
    'bark': ('a dog barking', ['a person shouting', 'a seal barking', 'a cough', 'a door knock']),
    'yip': ('a small dog yapping', ['a squeaky toy', 'a bird chirping', 'a person shouting', 'a cat meowing']),
    'crisp': ('a potato crisp dropped on the floor, a tiny crunch', ['a finger snap', 'a mouse click', 'a drop of water', 'a twig snapping']),
    'bag': ('a crisp packet landing on the floor with a crinkle', ['paper rustling', 'a plastic bag', 'a book dropped', 'rain']),
    'phone': ('a mobile phone buzzing as it vibrates on the floor', ['a bee buzzing', 'an electric razor', 'a doorbell buzzer', 'someone snoring']),
    'catch': ('a hand catching a phone, a soft slap', ['a hand clap', 'a punch', 'a book dropped', 'a door knock']),
    'boop': ('a soft cartoon boop', ['a mouse click', 'a water drop', 'a doorbell', 'a car horn']),
    'sparkle': ('a magical twinkling sparkle', ['a doorbell', 'a phone notification', 'wind chimes', 'glass breaking']),
    'ding': ('an elevator arriving with a ding', ['a doorbell', 'a microwave beep', 'a bicycle bell', 'a phone notification']),
    'pop': ('a cartoon pop', ['a finger snap', 'a water drop', 'a mouse click', 'a kiss']),
    'thud': ('a deep soft thud', ['a door knock', 'a gunshot', 'a hand clap', 'glass breaking']),
    'cutlery': ('cutlery clinking on plates at a dinner table', ['glass clinking', 'keys jingling', 'coins dropping', 'wind chimes']),
    'clink': ('a fork tapping a plate, a small clink', ['a glass tapped', 'a coin dropped', 'a bell', 'a mouse click']),
    'fork_scrape': ('a fork scraping on a plate', ['a squeaky door', 'chalk on a blackboard', 'a zipper', 'ice cubes in a glass']),
    'fork_stab': ('a fork stabbing food on a plate', ['a knife chopping', 'glass clinking', 'a footstep', 'a door knock']),
    'chair': ('a wooden chair creaking', ['a door creaking', 'a balloon squeak', 'a rubber stretch', 'a cat meowing']),
    'fade': ('a soft falling whoosh, like air let out of something', ['a doorbell', 'a phone notification', 'a chime', 'a person sighing', 'a door creaking']),
    'big_pop': ('a big bright cartoon pop', ['a gunshot', 'a hand clap', 'a door slamming', 'glass breaking']),
    'head_turn': ('a short fast swish', ['a gust of wind', 'a zipper', 'a snake hissing', 'a page turned']),
    'crunch': ('a dog crunching food', ['footsteps on gravel', 'paper crumpling', 'a crackling fire', 'ice cubes in a glass']),
    'bowl_drop': ('a phone dropped into a bowl of fruit, a soft thud', ['a door slamming', 'a book dropped', 'a punch', 'a drum hit']),
    'slide': ('a plate slid across a table', ['paper rustling', 'a whoosh', 'a broom sweeping', 'a zipper']),
    'suck': ('a short quick inward suck of air', ['a whoosh', 'a person gasping', 'a vacuum cleaner', 'a snake hissing']),
    'boing': ('a cartoon spring boing, a wobbling doing sound', ['a guitar string plucked', 'a bell', 'a car horn', 'a slide whistle']),
}


def rule(m):
    alts = [a['p'] for a in m.get('alts', [])]; p = m.get('p_vs_alts') or 0; z = m.get('z') or 0
    best_alt = max(alts) if alts else 0
    return bool((p > best_alt and z >= 3) or (p >= 0.6 and p >= 2 * best_alt))


def check(path, key):
    q, alts = CHECKS[key]
    m = api.match(path, q, alts=alts)
    out = {'query': q, 'p': round(m.get('p_vs_alts') or 0, 3), 'z': round(m.get('z') or 0, 2), 'verdict': m.get('verdict'),
           'alts': {a['query']: round(a['p'], 3) for a in m.get('alts', [])}, 'pass': rule(m),
           'sounds_like': [c['term'] for c in (m.get('closest_vocab') or [])[:3]]}
    if key == 'fade':                       # round 3: colour draining at a lunch table must not read as a doorbell or a chime
        out['not_a_bell'] = out['alts']['a doorbell'] < 0.1 and out['alts']['a chime'] < 0.1 and out['alts']['a phone notification'] < 0.1
        out['pass'] = out['pass'] and out['not_a_bell']
    if key == 'ohh':
        lab = {e['label']: e['p'] for e in api.describe(path, top=10).get('audioset', [])}
        out['speech'] = round(max([lab.get(k, 0.0) for k in SPEECH] + [0.0]), 3); out['labels'] = list(lab.items())[:5]
        out['pass'] = out['pass'] and out['speech'] < 0.3
    return out


def line(name, e):
    ba = max(e['alts'].items(), key=lambda kv: kv[1])
    return (f"{name:28s} {'PASS' if e['pass'] else 'fail'}  {100 * e['p']:5.1f} %  z {e['z']:+.1f}  best alt {ba[0]} {100 * ba[1]:.0f} %"
            f"  ~ {', '.join(e['sounds_like'])}" + (f"  speech {e['speech']}" if 'speech' in e else ''))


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
