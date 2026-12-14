#!/usr/bin/env python3
"""BGS fight score: write CREDITS.md for the installed score (the game's sound/score/) and for the bank
(audio/score/bank/), from bank.json and the instruments the composed cues actually play.

    python -I tools/score/score_credits.py [--events DIR] [--bank BANK/bank.json] [--rig RIG]
"""
import argparse, glob, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRATCH = os.environ.get('SCORE_SCRATCH', '/tmp/claude-0/-home-user/95fff3c4-43c8-5b0b-9d7b-75c96eb3ae8e/scratchpad/score')
RIG = os.environ.get('TTK_RIG', '/home/user/project-TTK/abuja-blockout/character-lab/arsenal-rig')

PACKAGES = [
    ('@minicut/music-samples-1 1.0.0', 'minicut-music-samples-1-1.0.0.tgz',
     'VSCO-2-CE and VCSL files, unchanged (CC0-1.0)'),
    ('@minicut/music-samples-2 1.0.0', 'minicut-music-samples-2-1.0.0.tgz', 'VSCO-2-CE files, unchanged (CC0-1.0)'),
    ('@audio-samples/piano-velocity4 1.0.5', 'audio-samples-piano-velocity4-1.0.5.tgz',
     'Salamander Grand Piano V3, velocity layer 4 of 16 (samples CC BY 3.0, Alexander Holm; package code MIT)'),
    ('@audio-samples/piano-velocity8 1.0.5', 'audio-samples-piano-velocity8-1.0.5.tgz', 'layer 8 of 16 (as above)'),
    ('@audio-samples/piano-velocity12 1.0.5', 'audio-samples-piano-velocity12-1.0.5.tgz', 'layer 12 of 16 (as above)'),
    ('tonejs-instrument-contrabass-wav 1.1.0', 'tonejs-instrument-contrabass-wav-1.1.0.tgz',
     'tonejs-instruments contrabass, arco (samples CC-BY 3.0, Nicholaus P. Brosowsky, recorded by Versilian Studios '
     '(VSO2); package code MIT)'),
]
VSCO_GIT = ('github.com/sgossner/VSCO-2-CE, branch master, commit 440300901dfe9275fd84e0b7763af1f8443ae62e '
            '(2020-08-04)', 'the VSCO-2-CE folders the npm subset leaves out (trumpet, tuba, horn and trombone '
            'staccato, string spiccato and pizzicato, timpani, cymbals, gong, snare, bass drum, glockenspiel, flute, '
            'the VSCO 1 giant and tenor drums): CC0 1.0. The npm copies were checked byte for byte against it.')
ATTRIBUTION = ('Piano: Salamander Grand Piano V3 by Alexander Holm (CC BY 3.0). Double bass samples: '
               'tonejs-instruments by Nicholaus P. Brosowsky (CC BY 3.0), recorded by Versilian Studios. Orchestra: '
               'Versilian Studios Chamber Orchestra 2: Community Edition (VSCO-2-CE) and the Versilian Community '
               'Sample Library (Sam Gossner, Simon Dalzell, Elan Hickler), CC0.')


def tarball_hashes():
    p = os.path.join(SCRATCH, 'src', 'TARBALLS.sha256')
    out = {}
    if os.path.exists(p):
        for line in open(p):
            h, f = line.split()
            out[f] = h
    return out


def sources(spec):
    """[(file, from, sha16)] of every recording an instrument was made from"""
    rows = set()
    if spec.get('made_from'):
        for s in spec['made_from']:
            rows.add(('(layered) ' + s, '', ''))
    for entry in list(spec.get('samples', {}).values()) + list(spec.get('takes', {}).values()):
        metas = []
        if 'layers' in entry:
            for v in entry['layers'].values():
                metas += v if isinstance(v, list) else [v]
        else:
            metas.append(entry)
        for mt in metas:
            if mt.get('source') and mt.get('source_sha256_16'):
                rows.add((mt['source'], mt.get('from', ''), mt['source_sha256_16']))
    return sorted(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--events', default=os.path.join(ROOT, 'audio', 'gen', 'score', 'events'))
    ap.add_argument('--bank', default=os.path.join(os.environ.get('SCORE_BANK', os.path.join(SCRATCH, 'bank')), 'bank.json'))
    ap.add_argument('--rig', default=RIG)
    a = ap.parse_args()
    B = json.load(open(a.bank))['instruments']
    used = {}
    for f in sorted(glob.glob(os.path.join(a.events, '*.json'))):
        if f.endswith('timing.json'):
            continue
        E = json.load(open(f))
        for e in E.get('events', []) + E.get('beds', []):
            used.setdefault(e['inst'], set()).add(os.path.basename(f)[:-5])
    hashes = tarball_hashes()
    L = []
    L.append('# Score: credits and licences\n')
    L.append('The BGS fight score (intro, FIGHT button, stage theme, three ultimates, victory and defeat) is original '
             'music written for this game as note lists in code and played through a sampler built from the free '
             'recordings below (cines-engine `claude-game/ttk-bgs-combat/tools/score/`: `score_compose.py`, '
             '`score_bank.py`, `score_render.py`, `score_dsp.py`, `score_make.py`). No generated music, no Stable '
             'Audio, no other game\'s music. The hall reverb, the sub hits and the risers are made in code.\n')
    L.append('## Attribution (CC BY 3.0), to show wherever the game credits its sound\n')
    L.append('> ' + ATTRIBUTION + '\n')
    L.append('## Where the recordings came from\n')
    L.append('| Source | SHA-256 | What |')
    L.append('| --- | --- | --- |')
    for name, tgz, what in PACKAGES:
        h = hashes.get(tgz, '')
        L.append('| npm `%s` (`%s`) | `%s` | %s |' % (name, tgz, h, what))
    L.append('| %s | git commit (above) | %s |' % (VSCO_GIT[0], VSCO_GIT[1]))
    L.append('')
    L.append('## Instruments these cues play\n')
    L.append('| Instrument | Played in | What | Licence | Recordings |')
    L.append('| --- | --- | --- | --- | --- |')
    for inst in sorted(used):
        spec = B.get(inst, {})
        L.append('| `%s` | %s | %s | %s | %d |' % (inst, ', '.join(sorted(used[inst])), spec.get('what', ''),
                                                   spec.get('licence', ''), len(sources(spec))))
    L.append('')
    L.append('## Every recording, by instrument (file name, where it came from, first 16 hex digits of its SHA-256)\n')
    for inst in sorted(used):
        rows = sources(B.get(inst, {}))
        if not rows:
            continue
        L.append('**%s**: ' % inst + '; '.join('%s%s' % (f, (' `%s`' % h) if h else '') for f, frm, h in rows) + '.\n')
        frms = sorted({frm for _, frm, _ in rows if frm})
        if frms:
            L.append('(from: %s)\n' % '; '.join(frms))
    text = '\n'.join(L) + '\n'
    for d in (os.path.join(a.rig, 'sound', 'score'), os.path.join(ROOT, 'audio', 'score', 'bank')):
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'CREDITS.md'), 'w').write(text)
        print('wrote', os.path.join(d, 'CREDITS.md'), len(text), 'bytes')


if __name__ == '__main__':
    main()
