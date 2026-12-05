#!/usr/bin/env python3
"""Q14's own sounds, made here with local Stable Audio and judged by earshot's ear model. Nothing paid.

    /root/leonxlnx/earshot/.venv/bin/python tools/sfx_q14.py [NAME ...]
        ->  audio/sfx/q14/lid.flac, hull.flac, chalk.flac, gear.flac and made.json
            (raw takes are cached in audio/gen/, which is not in the repository)

The author prefers effects made here to the sound a video model gives with a take. The scene needs four that the film
does not have yet:

  lid     one gunport lid: a latch thrown and a heavy wooden lid swung up to its stop. Ten of them open one after
          another in the ports shot ("a sound like a city unlocking its doors"). Three takes are kept (lid, lid_b,
          lid_c): one take ten times over is one man hammering
  hull    the timber of a ship as long as a cathedral, working: slow deep creaks. Over the armies, and inside the
          gun deck
  chalk   one stroke of chalk on slate: the signal being taken down. No local source gave one that the ear model
          tells from other dry scrapes (see PLAN['chalk']['tried']); the closest, a computed scrape, is kept, as failed
  gear    a rank of the armies shifting where they stand: leather, iron, cloth; nobody speaks

For each, a few takes are made (one seed each) and earshot is asked to choose between what the sound should be and
what it might be mistaken for; the take that wins by most is kept, cut to its useful part and finished as the film's
other sounds are (tools/sfx_make.py: 48 kHz, onset trimmed, peak -1 dBFS, fade-out, 24-bit FLAC). A sound whose best
take still loses the choice is written all the same, marked as failed: that is evidence for a person's ears, not a veto.
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import sfx_make as fm

OUT = P('audio/sfx/q14')
PLAN = {
    'lid': dict(prompt="Close-up foley: a heavy wooden hatch on iron hinges swung open, an iron latch thrown and one deep wooden thump as "
                       "the lid stops. A single hit, dry, outdoors.", dur=2.0, seeds=(201, 202, 203, 204), length=1.2, fout=0.25,
                check=('a heavy wooden hatch or door thudding open', ['a gunshot', 'a metal clang', 'a footstep', 'a drum hit'])),
    'lid_b': dict(prompt="Close-up foley: a heavy wooden hatch on iron hinges swung open, an iron latch thrown and one deep wooden thump as "
                         "the lid stops. A single hit, dry, outdoors.", dur=2.0, seeds=(202,), length=1.2, fout=0.25,
                  check=('a heavy wooden hatch or door thudding open', ['a gunshot', 'a metal clang', 'a footstep', 'a drum hit'])),
    'lid_c': dict(prompt="Close-up foley: a heavy wooden hatch on iron hinges swung open, an iron latch thrown and one deep wooden thump as "
                         "the lid stops. A single hit, dry, outdoors.", dur=2.0, seeds=(204,), length=1.2, fout=0.25,
                  check=('a heavy wooden hatch or door thudding open', ['a gunshot', 'a metal clang', 'a footstep', 'a drum hit'])),
    'hull': dict(prompt="A huge old wooden ship's hull under strain: slow, deep, long creaks and groans of massive oak timbers, low and "
                        "heavy, close, no water, no voices.", dur=8.0, seeds=(211, 212, 213), length=7.0, fout=0.6,
                 check=('a large wooden ship creaking', ['a door creaking', 'wind blowing', 'thunder', 'an engine'])),
    'chalk': dict(want="one short stroke of chalk on a slate blackboard, a dry scrape", seed=1, length=0.4, fout=0.08,
                  check=('chalk scraping on a blackboard', ['a pencil writing on paper', 'a zipper', 'a match being struck', 'sandpaper on wood']),
                  tried=["Stable Audio, 'one short firm stroke of chalk drawn across a slate blackboard', four seeds: each heard as a zipper (78 to 98 % of the choice)",
                         "Stable Audio, 'writing on a chalkboard with a piece of chalk', two seeds: as a whole, chalk stands high among everything the ear model knows (z +4.0, +3.8) but loses to 'a pencil writing on paper' or 'sandpaper on wood'; single strokes cut from it lose to sandpaper (z +1.6 to +2.3)",
                         "computed here, band-limited noise with a catch-and-slip roughness, four settings: each heard as a match being struck or a zipper",
                         "earshot's own design from the words above, three seeds: each heard as sandpaper on wood (80 to 96 %), chalk second (4 to 18 %, z +2.8 to +2.9). The best of these is kept",
                         "for comparison only, the video take's own sound at its second stroke: passes as chalk (94 % of the choice). Not used: the author prefers effects made here"]),
    'gear': dict(prompt="A rank of soldiers shifting their weight where they stand: leather straps creaking, iron buckles and wooden spear "
                        "shafts knocking softly, cloth, many men, outdoors, quiet, no voices.", dur=6.0, seeds=(231, 232, 233), length=5.0, fout=0.5,
                 check=('people shifting in leather and metal gear', ['footsteps on gravel', 'coins jingling', 'wind blowing', 'horses walking'])),
}


def main():
    os.makedirs(OUT, exist_ok=True); made = {}
    only = sys.argv[1:]
    if only and os.path.exists(os.path.join(OUT, 'made.json')):
        made = json.load(open(os.path.join(OUT, 'made.json')))
    for name, pl in PLAN.items():
        if only and name not in only:
            continue
        if 'want' in pl:                                                     # no local model gave this sound: earshot designs it from words (computed, no model)
            import subprocess
            raw = os.path.join(fm.GEN, f"earshot_q14_{name}_s{pl['seed']}.wav"); os.makedirs(fm.GEN, exist_ok=True)
            subprocess.run(['/root/leonxlnx/earshot/.venv/bin/earshot', 'make', pl['want'], '-o', raw, '--seed', str(pl['seed']), '--mono'], check=True, capture_output=True)
            m = fm.mono(fm.read(raw)); on = max(0, fm.onset(m) - int(0.003 * fm.SR)); y, fin = fm.finish(m[on:on + int(pl['length'] * fm.SR)], trim=False, fout=pl['fout'])
            path = os.path.join(OUT, f'{name}.flac'); fm.write_flac(path, y); L = fm.listen(path, pl['check'][0], pl['check'][1])
            made[name] = {'made_by': "earshot's design from words (computed, no model; MIT)", 'words': pl['want'], 'seed': pl['seed'], 'kept_seconds': pl['length'], 'gain_db': fin['gain_db'],
                          'ear_model': {'asked': pl['check'][0], 'against': pl['check'][1], 'pass': L['pass'], 'result': L['result'], 'sounds_like': L['sounds_like'], 'describe': L['describe']},
                          'also_tried': pl['tried']}
            print(f"{name}: earshot's design, seed {pl['seed']} ({'pass' if L['pass'] else 'FAIL'}: {L['result']})", flush=True)
            continue
        best = None; tried = []
        for seed in pl['seeds']:
            x, rec = fm.sa('sfx', pl['prompt'], pl['dur'], seed, quiet=True)
            m = fm.mono(x); on = max(0, fm.onset(m) - int(0.003 * fm.SR)); seg = m[on:on + int(pl['length'] * fm.SR)]
            if len(seg) < int(0.2 * fm.SR):
                tried.append({'seed': seed, 'result': 'too short after its onset'}); continue
            y, fin = fm.finish(seg, trim=False, fout=pl['fout'])
            tmp = os.path.join(OUT, f'_{name}_{seed}.flac'); fm.write_flac(tmp, y)
            L = fm.listen(tmp, pl['check'][0], pl['check'][1])
            alt = max(L['alts'], key=lambda a: a['p'])
            score = L['p_vs_alts'] - alt['p']
            tried.append({'seed': seed, 'pass': L['pass'], 'result': L['result'], 'sounds_like': L['sounds_like'][:3], 'raw_peak_dbfs': rec['raw_peak_dbfs'],
                          'raw_clipped_samples': rec['raw_clipped_samples']})
            print(f"  {name} seed {seed}: {'pass' if L['pass'] else 'fail'}: {L['result']}; sounds like {', '.join(L['sounds_like'][:3])}", flush=True)
            if best is None or (L['pass'], score) > (best[0], best[1]):
                best = (L['pass'], score, seed, tmp, fin, L)
        ok, _, seed, tmp, fin, L = best
        os.replace(tmp, os.path.join(OUT, f'{name}.flac'))
        for t in tried:
            p = os.path.join(OUT, f"_{name}_{t['seed']}.flac")
            if os.path.exists(p):
                os.remove(p)
        made[name] = {'prompt': pl['prompt'], 'asked_seconds': pl['dur'], 'seed': seed, 'model': 'Stable Audio 3.0 Small SFX, local (audio.cpp, CPU)',
                      'kept_seconds': pl['length'], 'gain_db': fin['gain_db'], 'ear_model': {'asked': pl['check'][0], 'against': pl['check'][1], 'pass': ok,
                      'result': L['result'], 'sounds_like': L['sounds_like'], 'describe': L['describe']}, 'takes_tried': tried}
        print(f"{name}: kept seed {seed} ({'pass' if ok else 'FAIL'}: {L['result']})", flush=True)
    json.dump(made, open(os.path.join(OUT, 'made.json'), 'w'), indent=1)
    print('wrote audio/sfx/q14/ and made.json')


if __name__ == '__main__':
    main()
