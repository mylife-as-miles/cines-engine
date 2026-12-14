"""Install the BGS fight's designed sounds in the game: FLAC 48 kHz mono, a generated bank module and the credits.

    <earshot venv>/bin/python tools/sfx/install_sfx.py [--game /home/user/project-TTK]

Reads $SFX_BUILD/build.json (tools/sfx/design_sfx.py) and writes, in project-TTK abuja-blockout/character-lab/arsenal-rig:
  sound/sfx/<sound>-<n>.flac   16-bit FLAC, 48 kHz, mono (every sound is centred; the mixer up-mixes to both speakers)
  sound/sfx/CREDITS.md         Stability AI Community License, and where the prompts, seeds and checks are
  storm/sfx-bank.mjs           per sound: files, gain (dB on the sfx bus), peak time, length, pitch spread, level

Levels. Each sound has a target 'level' in dB against the voice: its loudest 400 ms (BS.1770 momentary maximum), as it
leaves the game's mixer, sits that far under the voice lines' median momentary maximum as they are heard, both measured
with the same one-channel meter. The voice reference is measured from the lines in scholar-voice/ at install time, so a
new cast re-levels the effects when this is run again. 'As heard' follows the code (tools/sfx/webmix.py): the effects
go through the sfx bus (-3 dB), the glue and the limiter (their make-up gains taken back, so unity below -12 dBFS);
the voice plays on the voice bus (0 dB) through the same chain (--voice mixer, the default), or outside the mixer at
volume .74 (--voice html, the old createCurriculumVoice, kept for comparison). Each sound's gain is found by running its
takes through that chain until the level is met (0.1 dB).
FLACs no longer in the bank are removed from sound/sfx/.
"""
import argparse, glob, json, os, subprocess, sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import design_sfx as ds  # noqa: E402
import stable_sfx as sa  # noqa: E402
import webmix as wm  # noqa: E402


def voice_reference(rig, path):
    vals = []
    for f in sorted(glob.glob(os.path.join(rig, 'scholar-voice', '*.mp3'))):
        x = sa.decode(f).mean(axis=1).astype(np.float64)
        if path == 'mixer':
            x = wm.master(x * wm.lin(wm.BUSES['voice']))
        else:
            x = x * wm.lin(wm.VOICE_HTML_DB)
        vals.append(ds.momentary_max(x))
    return float(np.median(vals)), len(vals)


def heard(xs, gain):
    """mean momentary maximum of a sound's takes as they leave the mixer at this play gain"""
    return float(np.mean([ds.momentary_max(wm.master(x * wm.lin(gain + wm.BUSES['sfx']))) for x in xs]))


def solve_gain(xs, target):
    g = target - float(np.mean([ds.momentary_max(x) for x in xs])) - wm.BUSES['sfx'] - sum(wm.net_makeup_db())
    for _ in range(8):
        miss = target - heard(xs, g)
        if abs(miss) < 0.1:
            break
        g += miss
    return g, heard(xs, g)


def flac(src, dst):
    tmp = dst + '.partial.flac'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '48000', '-sample_fmt', 's16',
                    '-map_metadata', '-1', '-fflags', '+bitexact', '-c:a', 'flac', '-compression_level', '8', tmp],
                   check=True)
    os.replace(tmp, dst)


# earshot designs that play a learned design's take reshaped (earshot/sounds/motion.py: flick/paper "a sheet flicked: a
# real page turned (page/turn)"); the others are learned themselves or synthesised in code.
EARSHOT_DERIVED = {'flick/paper': 'page/turn'}


def earshot_sources():
    """design id -> its source recordings, from earshot's own credits file (data/resyn/CREDITS.md)"""
    try:
        import earshot
        path = os.path.join(os.path.dirname(earshot.__file__), 'data', 'resyn', 'CREDITS.md')
        out = {}
        for ln in open(path):
            if ln.startswith('- `') and '` (' in ln:
                d = ln[3:ln.index('`', 3)]
                src = ln[ln.index('): ') + 3:].strip()
                out.setdefault(d, []).append(src)
        return out
    except (ImportError, OSError):
        return {}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--game', default='/home/user/project-TTK')
    ap.add_argument('--voice', choices=['html', 'mixer'], default='mixer',
                    help='how the voice lines play: on the voice bus at 0 dB (the game) or outside the mixer at .74 (old)')
    a = ap.parse_args()
    rig = os.path.join(a.game, 'abuja-blockout', 'character-lab', 'arsenal-rig')
    out = os.path.join(rig, 'sound', 'sfx')
    os.makedirs(out, exist_ok=True)
    build = json.load(open(os.path.join(ds.BUILD, 'build.json')))
    design = json.load(open(ds.DESIGN))
    vref, nlines = voice_reference(rig, a.voice)
    bank, keep, total = {}, set(), 0
    for sid in design['sounds']:
        b = build.get(sid)
        if not b:
            sys.exit(f'install_sfx: {sid} is not built (run design_sfx.py)')
        files, xs = [], []
        for r in b['variants']:
            xs.append(sf.read(os.path.join(ds.BUILD, r['file']), dtype='float64')[0])
            dst = os.path.join(out, r['file'].replace('.wav', '.flac'))
            flac(os.path.join(ds.BUILD, r['file']), dst)
            files.append(os.path.basename(dst))
            keep.add(os.path.basename(dst))
            total += os.path.getsize(dst)
        gain, got = solve_gain(xs, vref + b['level'])
        bank[sid] = {'files': files, 'gain': round(gain, 2), 'heard': round(got - vref, 2), 'peak': round(b.get('contact_s', b['variants'][0]['peak_s']), 3),
                     'length': round(max(r['length_s'] for r in b['variants']), 3), 'spread': b['spread'],
                     'level': b['level']}
    for f in glob.glob(os.path.join(out, '*.flac')):
        if os.path.basename(f) not in keep:
            os.remove(f)
    # The bank module: data only, generated.
    lines = ["// Owner: Foley. Written by cines-engine claude-game/ttk-bgs-combat/tools/sfx/install_sfx.py; do not edit by hand.",
             f"// files: takes of one sound (round robin by hit). gain: dB on the sfx bus, so the sound's loudest 400 ms sits",
             f"// 'level' dB under the voice lines as heard (voice reference {vref:.1f} LUFS momentary maximum, median of {nlines}",
             f"// lines, voice {'outside the mixer at .74' if a.voice == 'html' else 'on the voice bus at 0 dB'}; effects on the sfx bus; both through the glue and limiter",
             "// with their make-up taken back; one-channel BS.1770 meter for both). peak: seconds from the file's start to the moment that lands on",
             "// its tick (an impact's transient, 3 ms in: every impact file starts on it; a whoosh's crest plus a few ms, so a swing is started",
             "// that long before its contact). spread: random-free pitch spread per hit (storm/sfx-cues.mjs).",
             "export const sfxBase=new URL('../sound/sfx/',import.meta.url);",
             "export const sfxBank=Object.freeze({"]
    rows = []
    for sid, e in bank.items():
        files = ','.join(f"'{f}'" for f in e['files'])
        rows.append(f"  '{sid}':Object.freeze({{files:Object.freeze([{files}]),gain:{e['gain']},peak:{e['peak']},"
                    f"length:{e['length']},spread:{e['spread']},level:{e['level']}}})")
    lines.append(',\n'.join(rows))
    lines.append('});')
    lines.append("export const sfxUrls=()=>Object.values(sfxBank).flatMap(entry=>entry.files.map(file=>new URL(file,sfxBase)));")
    open(os.path.join(rig, 'storm', 'sfx-bank.mjs'), 'w').write('\n'.join(lines) + '\n')
    used, learned = {}, {}
    for sid, s in design['sounds'].items():
        for v in s['variants']:
            for L in (v['layers'] if isinstance(v, dict) else v):
                for key, into in (('rec', used), ('earshot', learned)):
                    if key in L:
                        name = L[key].split('#')[0]
                        into.setdefault(name, [])
                        if sid not in into[name]:
                            into[name].append(sid)
    recs = ''.join(f"- `{r}` in {', '.join(used[r])}: \"{design['recordings'][r]['title']}\" by "
                   f"{design['recordings'][r]['author']}, Freesound {design['recordings'][r]['freesound']}, "
                   f"{design['recordings'][r]['licence']}, {design['recordings'][r]['url']}\n" for r in sorted(used))
    es = earshot_sources()
    def basis(d):
        if d in es:
            return 'rebuilt from: ' + '; '.join(es[d])
        if EARSHOT_DERIVED.get(d) in es:
            return f"a take of `{EARSHOT_DERIVED[d]}` reshaped in code, rebuilt from: " + '; '.join(es[EARSHOT_DERIVED[d]])
        return 'synthesised in code by earshot (no recording)'
    lrn = ''.join(f"- `{d}` in {', '.join(learned[d])}: {basis(d)}\n" for d in sorted(learned))
    credits = f"""# Sound effects: credits

The BGS fight's sound effects ({len(keep)} files, {len(bank)} sounds, {total / 1e6:.2f} MB) were made for Project TTK with
**Stable Audio 3.0 Small SFX** (Stability AI), run locally on CPU through audio.cpp (q8_0 GGUF, 8 steps, guidance 1.0),
**{len(used)} CC0 recordings from Freesound** and **{len(learned)} designs of the earshot catalogue** (MIT), then trimmed,
tuned to the score's key (D minor), layered, put in one shared room and levelled in code.

## Recordings (CC0 1.0, no attribution required; credited anyway)

Taken from the CC0 library cines-engine `claude-film/one-too-many/audio/sfx/` (its `audio/CREDITS.md`), which trimmed
them from the Freesound originals below.

{recs}
## earshot catalogue designs (MIT; rebuilt from CC0 recordings)

earshot (github.com/Leonxlnx/earshot, MIT licence; "every sound it makes is yours to use") renders each design from a
few kilobytes of numbers analysed from public-domain recordings; no audio of the originals is shipped. Each layer is one
seeded take (`earshot make --sound <design> --seed <n> --mono`; the seed is in `audio/sfx/design.json`). The recordings
each design was rebuilt from, as earshot's `earshot/data/resyn/CREDITS.md` credits them (all CC0 1.0):

{lrn}
## Generated audio

- Licence of the generated audio: **Stability AI Community License** (https://stability.ai/license). Free for
  commercial use by individuals and organisations below USD 1M annual revenue; above that an Enterprise licence is
  needed. The GGUF conversion of the weights does not change their licence.
- Prompts, seeds and the layer recipe of every file: cines-engine `claude-game/ttk-bgs-combat/audio/sfx/plan.json`
  and `audio/sfx/retakes.json` (every take) and `audio/sfx/design.json` (how the takes and recordings are layered and tuned into these files).
- How each take was heard (earshot match, describe and rank, with the pass rule): `audio/sfx/check.json`.
- Tools: `claude-game/ttk-bgs-combat/tools/sfx/` (`stable_sfx.py`, `listen_sfx.py`, `design_sfx.py`,
  `install_sfx.py`, `review_sfx.py`, `webmix.py`, `exchange.mjs`), adapted from the cines-engine handbook's Crownfall tools.
- Where each sound plays in the fight: `audio/sfx/SOUND_MAP.md`; the triggers are `storm/sfx-cues.mjs` and the levels
  `storm/sfx-bank.mjs` (generated).

The coded fallback (`synthesizeImpact` in `arsenal-impact.mjs`) plays a hit while its sample loads or if it fails.
"""
    open(os.path.join(out, 'CREDITS.md'), 'w').write(credits)
    print(f'install_sfx: {len(bank)} sounds, {len(keep)} files, {total / 1e6:.2f} MB; voice reference {vref:.1f} LUFS '
          f'(median momentary max of {nlines} lines)')
    for sid, e in bank.items():
        print(f"  {sid:15s} level {e['level']:+5.1f} (heard {e['heard']:+5.1f})  gain {e['gain']:+6.2f} dB  peak {e['peak']:.3f} s  "
              f"x{len(e['files'])}")


if __name__ == '__main__':
    main()
