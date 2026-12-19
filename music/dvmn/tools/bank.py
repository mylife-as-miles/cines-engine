#!/usr/bin/env python3
"""D.V.M.N.: build the recorded-orchestra sample bank that tools/render.py plays the strings, winds, brass and
timpani from. Free sources only, fetched from the npm registry and read as audio (nothing in them is run).

    python music/dvmn/tools/bank.py --src SCRATCH_DIR      -> music/dvmn/bank/<instrument>/*.flac + bank.json

Sources:
  VSCO-2-CE (Versilian Studios Chamber Orchestra 2, Community Edition, CC0 1.0), carried byte for byte by the npm
    packages @minicut/music-samples-1 and -2 1.0.0: Violin Section sustain with vibrato, Cello Section spiccato,
    F horn, tenor trombone and tuba sustains, timpani, and (VSCO 1) the concert bass drum.
  tonejs-instruments by Nicholaus P. Brosowsky (npm tonejs-instrument-<name>-wav 1.1.0, samples CC-BY 3.0, recorded
    as VSO2 by Versilian Studios): flute, clarinet, trumpet.
  The cello section sustain and the double bass are already in TWELVE's bank (ai-film/twelve/audio/score/bank) and
    are read from there.

Each recording is trimmed to its onset, its pitch measured (pYIN), its steady part found for looping, and it is
written as 24-bit FLAC at 48 kHz. All dynamics of one note keep their recorded level difference; the loudest is set
to -20 dBFS over its steady part, so every note of an instrument plays at one level and velocity does the rest.
"""
import argparse, glob, hashlib, json, os, re, shutil, subprocess, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, os.path.join(REPO, 'ai-film', 'twelve', 'tools'))
import score_dsp as D                                                    # noqa: E402

BANK = os.path.join(ROOT, 'bank')
SR = D.SR
NOTE = {'C': 0, 'C#': 1, 'Cs': 1, 'D': 2, 'D#': 3, 'Ds': 3, 'E': 4, 'F': 5, 'F#': 6, 'Fs': 6, 'G': 7, 'G#': 8,
        'Gs': 8, 'A': 9, 'A#': 10, 'As': 10, 'B': 11}
NPM = 'https://registry.npmjs.org'
MS = {1: f'{NPM}/@minicut/music-samples-1/-/music-samples-1-1.0.0.tgz',
      2: f'{NPM}/@minicut/music-samples-2/-/music-samples-2-1.0.0.tgz'}
# measured with a wide pitch window: two tonejs trumpet files are named an octave low; the top clarinet note
# measures a semitone flat of its name and is out of this score's range anyway
FIX = {('trumpet', 'C3.wav'): 60, ('trumpet', 'As3.wav'): 70}
DROP = {('clarinet', 'Fs6.wav')}
LIC_VSCO = 'CC0 1.0 (VSCO-2-CE, Versilian Studios: recorded by Sam Gossner and Simon Dalzell, cut by Elan Hickler)'
LIC_TONEJS = 'CC-BY 3.0 (tonejs-instruments by Nicholaus P. Brosowsky; recorded as VSO2 by Versilian Studios)'


def midi_of(name, octave_shift=0):
    m = re.match(r'([A-G](?:#|s)?)(-?\d)', name)
    return 12 * (int(m.group(2)) + 1 + octave_shift) + NOTE[m.group(1)]


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def fetch(url, dest, members):
    """stream an npm tarball and unpack only `members` (tar wildcards)"""
    os.makedirs(dest, exist_ok=True)
    curl = subprocess.Popen(['curl', '-sSfL', url], stdout=subprocess.PIPE)
    subprocess.run(['tar', '-xz', '-C', dest, '--wildcards', *members], stdin=curl.stdout, check=True)
    assert curl.wait() == 0, url


def onset(x, floor_db=-45.0):
    m = np.abs(D.mono(x))
    i = int(np.argmax(m > m.max() * D.lin(floor_db)))
    return max(0, i - int(0.003 * SR))


def pitch(x, nominal, t0, t1):
    """the note it sounds, as fractional MIDI; None when the measurement does not land within 45 cents"""
    f = 440 * 2 ** ((nominal - 69) / 12)
    m = D.measure_pitch(x, max(25, f / 1.5), min(4000, f * 1.5), t0, t1)
    return None if m is None or abs(m - nominal) > 0.45 else m


def prep(path, nominal, kind, max_len):
    """-> (audio, info) trimmed, measured, not yet levelled"""
    x = D.read(path)
    x = D.as2d(x)[onset(x):].copy()
    k = int(0.002 * SR); x[:k] *= D.rcos(k)[:, None]
    if len(x) > max_len * SR:
        x = D.fades(x[:int(max_len * SR)], 0, min(0.8, max_len * 0.2))
    info = {'source': os.path.basename(path), 'source_sha256_16': sha(path), 'nominal': nominal}
    if kind == 'sustain':
        ls, le, ra = D.analyse_sustain(x)
        info.update(loop_s=[ls, le], release_at_s=ra)
        level = float(np.median(D.env_db(x[int(ls * SR):int(le * SR)], 0.1)))
        m = pitch(x, nominal, ls, le)
    else:
        level = D.db(D.rms(x[:int(0.25 * SR)]))
        m = pitch(x, nominal, 0.02, min(len(x) / SR, 0.6)) if kind == 'short' else None
    info['root'] = round(m if m is not None else float(nominal), 3)
    info['tuned'] = m is not None
    return x, info, level


def timp_root(x):
    """a timpano's principal tone, the (1,1) mode: the lowest strong partial that has another strong partial about
    1.5 times above it (the (2,1) mode), as fractional MIDI"""
    m = D.mono(x)[int(0.05 * SR):int(1.5 * SR)]
    F = np.abs(np.fft.rfft(m * np.hanning(len(m)), 1 << 18)); f = np.fft.rfftfreq(1 << 18, 1 / SR)
    sel = (f > 50) & (f < 700); F, f = F[sel], f[sel]
    pk = [i for i in range(1, len(F) - 1) if F[i] > F[i - 1] and F[i] > F[i + 1] and F[i] > F.max() * D.lin(-20)]
    for i in sorted(pk):
        if any(1.44 < f[j] / f[i] < 1.56 for j in pk):
            return round(float(69 + 12 * np.log2(f[i] / 440)), 2)
    raise ValueError('no (1,1)/(2,1) pair')


def build(name, files, kind, max_len, licence, what, layers_by=None, rr_by=None, root_of=None, mono=False):
    """files: list of paths; root_of(path) -> nominal MIDI; layers_by(path) -> layer index; rr_by -> round robin"""
    d = os.path.join(BANK, name)
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    groups = {}
    for p in files:
        groups.setdefault(root_of(p), []).append(p)
    out = []
    for nominal, ps in sorted(groups.items()):
        made = []
        for p in ps:
            x, info, level = prep(p, nominal, kind, max_len)
            if mono:
                x = D.mono(x)[:, None]
            info['layer'] = layers_by(p) if layers_by else 0
            info['rr'] = rr_by(p) if rr_by else 0
            made.append((x, info, level))
        if name == 'timpani':
            for x, info, _ in made:
                info['root'], info['tuned'] = timp_root(x), True
        top = max(m[2] for m in made)
        for x, info, level in made:
            g = -20.0 - top
            info['gain_db'] = round(level - top, 2)          # this take against the note's loudest take
            fn = f"{nominal}_v{info['layer']}_r{info['rr']}.flac"
            D.write(os.path.join(d, fn), x * D.lin(g), subtype='PCM_24')
            info['file'] = f'{name}/{fn}'; info['len_s'] = round(len(x) / SR, 3)
            out.append(info)
        roots = ', '.join(f"{i['root']:.2f}" + ('' if i['tuned'] else '?') for _, i, _ in made[:1])
        print(f'{name:9s} {nominal:3d} takes {len(made)} root {roots}', flush=True)
    nl = max(i['layer'] for i in out) + 1
    return {'kind': kind, 'layers': nl, 'samples': out, 'licence': licence, 'what': what}


def vsco_layer(p, tags):
    for i, t in enumerate(tags):
        if f'_{t}_' in os.path.basename(p) or os.path.basename(p).endswith(f'_{t}.wav'):
            return i
    raise ValueError(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True, help='scratch folder for the downloads (emptied as it goes)')
    a = ap.parse_args()
    os.makedirs(BANK, exist_ok=True)
    jpath = os.path.join(BANK, 'bank.json')
    bank = json.load(open(jpath)) if os.path.exists(jpath) else {}

    def save():
        json.dump(bank, open(jpath, 'w'), indent=1)

    # --- package 2: violin section, cello section spiccato, timpani, bass drum
    src = os.path.join(a.src, 'ms2')
    if not all(k in bank for k in ('violins', 'cello_spic', 'timpani', 'bassdrum')):
        fetch(MS[2], src, ['package/VSCO-2-CE/Strings/Violin Section/*', 'package/VSCO-2-CE/Strings/Cello Section/spic/*',
                           'package/VSCO-2-CE/Percussion/Timpani/*', 'package/VSCO-2-CE/VSCO 1 Percussion/*'])
        v = os.path.join(src, 'package', 'VSCO-2-CE')
        fs = sorted(glob.glob(os.path.join(v, 'Strings', 'Violin Section', 'susVib', '*.wav')))
        bank['violins'] = build('violins', fs, 'sustain', 8, LIC_VSCO,
                                'VSCO-2-CE Violin Section, sustain with vibrato (susVib), two bow weights',
                                layers_by=lambda p: vsco_layer(p, ['v1', 'v2']),
                                root_of=lambda p: midi_of(os.path.basename(p).split('_')[2], +1))
        save()
        fs = sorted(glob.glob(os.path.join(v, 'Strings', 'Cello Section', 'spic', '*.wav')))
        bank['cello_spic'] = build('cello_spic', fs, 'short', 1.5, LIC_VSCO,
                                   'VSCO-2-CE Cello Section, spiccato, two dynamics, two round robins',
                                   layers_by=lambda p: vsco_layer(p, ['v1', 'v2']),
                                   rr_by=lambda p: int(re.search(r'RR(\d)', p).group(1)) - 1,
                                   root_of=lambda p: midi_of(os.path.basename(p).split('_')[1], +1))
        save()
        fs = sorted(glob.glob(os.path.join(v, 'Percussion', 'Timpani', '*.wav')))
        # three drums; their pitch is measured below, so the nominal is just the drum number
        bank['timpani'] = build('timpani', fs, 'hit', 6, LIC_VSCO, 'VSCO-2-CE timpani, three drums, f, two round robins',
                                rr_by=lambda p: int(re.search(r'rr(\d)', p).group(1)) - 1,
                                root_of=lambda p: int(re.search(r'Timpani(\d)', p).group(1)))
        save()
        fs = sorted(glob.glob(os.path.join(v, 'VSCO 1 Percussion', 'drums', 'bass', '*.wav')))
        dyn = ['mp', 'ff', 'fff']
        bank['bassdrum'] = build('bassdrum', fs, 'hit', 5, LIC_VSCO, 'VSCO 1 concert bass drum, mp / ff / fff',
                                 layers_by=lambda p: dyn.index(re.search(r'bdrum_(\w+?)_', p).group(1)),
                                 rr_by=lambda p: int(re.search(r'_(\d)\.wav', p).group(1)) - 1,
                                 root_of=lambda p: 0)
        save()
        shutil.rmtree(src)

    # --- package 1: brass
    src = os.path.join(a.src, 'ms1')
    if not all(k in bank for k in ('horn', 'trombone', 'tuba')):
        fetch(MS[1], src, ['package/VSCO-2-CE/Brass/F Horn/*', 'package/VSCO-2-CE/Brass/Tenor Trombone/*',
                           'package/VSCO-2-CE/Brass/Tuba/*'])
        v = os.path.join(src, 'package', 'VSCO-2-CE', 'Brass')
        for key, folder, what in (('horn', 'F Horn', 'VSCO-2-CE F horn, sustain, up to four dynamics'),
                                  ('trombone', 'Tenor Trombone', 'VSCO-2-CE tenor trombone, sustain, up to three dynamics'),
                                  ('tuba', 'Tuba', 'VSCO-2-CE tuba, sustain, up to three dynamics')):
            fs = sorted(glob.glob(os.path.join(v, folder, 'sus', '*.wav')))
            bank[key] = build(key, fs, 'sustain', 8, LIC_VSCO, what,
                              layers_by=lambda p: int(re.search(r'_v(\d)_', p).group(1)) - 1,
                              root_of=lambda p: midi_of(os.path.basename(p).split('_')[2], +1))
            save()
        shutil.rmtree(src)

    # --- tonejs-instruments: flute, clarinet, trumpet (one dynamic each, mono)
    for key in ('flute', 'clarinet', 'trumpet'):
        if key in bank:
            continue
        src = os.path.join(a.src, 'tj_' + key)
        fetch(f'{NPM}/tonejs-instrument-{key}-wav/-/tonejs-instrument-{key}-wav-1.1.0.tgz', src, ['package/*.wav'])
        fs = sorted(f for f in glob.glob(os.path.join(src, 'package', '*.wav'))
                    if (key, os.path.basename(f)) not in DROP)
        bank[key] = build(key, fs, 'sustain', 8, LIC_TONEJS, f'tonejs-instruments {key} (VSO2), sustain, one dynamic',
                          root_of=lambda p: FIX.get((key, os.path.basename(p)), midi_of(os.path.basename(p)[:-4])),
                          mono=True)
        save()
        shutil.rmtree(src)
    print('bank:', ', '.join(f"{k} ({len(v['samples'])})" for k, v in bank.items()))


if __name__ == '__main__':
    main()
