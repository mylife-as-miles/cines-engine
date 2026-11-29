#!/usr/bin/env python3
"""Q14's own sounds, made here with local Stable Audio and judged by earshot's ear model. Nothing paid.

    /root/leonxlnx/earshot/.venv/bin/python tools/sfx_q14.py
        ->  audio/sfx/q14/lid.flac, hull.flac, chalk.flac, gear.flac and made.json
            (raw takes are cached in audio/gen/, which is not in the repository)

The author prefers effects made here to the sound a video model gives with a take. The scene needs four that the film
does not have yet:

  lid     one gunport lid: a latch thrown and a heavy wooden lid swung up to its stop. Ten of them open one after
          another in the ports shot ("a sound like a city unlocking its doors")
  hull    the timber of a ship as long as a cathedral, working: slow deep creaks. Over the armies, and inside the
          gun deck
  chalk   one stroke of chalk on slate: the signal being taken down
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
    'hull': dict(prompt="A huge old wooden ship's hull under strain: slow, deep, long creaks and groans of massive oak timbers, low and "
                        "heavy, close, no water, no voices.", dur=8.0, seeds=(211, 212, 213), length=7.0, fout=0.6,
                 check=('a large wooden ship creaking', ['a door creaking', 'wind blowing', 'thunder', 'an engine'])),
    'chalk': dict(prompt="Close-up foley: one short firm stroke of chalk drawn across a slate blackboard, a dry scrape, quiet, dry.",
                  dur=1.5, seeds=(221, 222, 223, 224), length=0.6, fout=0.12,
                  check=('chalk scraping on a blackboard', ['a pencil writing on paper', 'a zipper', 'a match being struck', 'sandpaper on wood'])),
    'gear': dict(prompt="A rank of soldiers shifting their weight where they stand: leather straps creaking, iron buckles and wooden spear "
                        "shafts knocking softly, cloth, many men, outdoors, quiet, no voices.", dur=6.0, seeds=(231, 232, 233), length=5.0, fout=0.5,
                 check=('people shifting in leather and metal gear', ['footsteps on gravel', 'coins jingling', 'wind blowing', 'horses walking'])),
}


def main():
    os.makedirs(OUT, exist_ok=True); made = {}
    for name, pl in PLAN.items():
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
