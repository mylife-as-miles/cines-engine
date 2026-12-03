"""Stable Audio 3.0 Small SFX takes for the BGS fight (Stability AI Community License: free for commercial use below
USD 1M annual revenue), made on CPU with audio.cpp. Adapted from cines-engine
claude-game/crownfall-ealdholt-opening/tools/stable_sfx.py: same finish, but audio.cpp is driven directly with one
--request-sequence session for every take (the model loads once; about 20 s a take on 2 threads here).

    python tools/sfx/stable_sfx.py [--only tr_punch_snap,bd_punch] [--seeds 101,102] [--force]

Wrap it in the shared audio lock (TEAM.md):
    flock $SCRATCH/audio.lock python tools/sfx/stable_sfx.py

Every take in audio/sfx/plan.json ('takes', one per seed) is generated from its prompt, dur and seed, then finished:
resampled to 48 kHz (soxr), cut to start on its first audible energy (the first 1 ms frame within 40 dB of the take's
peak, held in 3 of the next 10 frames, less 3 ms so the attack stays whole, with a 2 ms de-click), peak-normalised to
-1 dBFS, faded out over its last 0.15 s, and written as 24-bit stereo WAV to $SFX_TAKES/<id>/<seed>.wav (the scratchpad;
raw takes are never committed). Near-silent takes (raw peak < -70 dBFS) are rejected. takes.json beside them records
what every file was made from and what the finish did.

Environment: AUDIOCPP_CLI, SA_SFX_MODEL (the GGUF), SFX_TAKES (output dir), AUDIOCPP_THREADS (default 2).
Needs ffmpeg and numpy (the earshot venv has both).
"""
import argparse, json, os, subprocess, sys, tempfile, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PLAN = os.path.join(ROOT, 'audio', 'sfx', 'plan.json')
SCRATCH = '/tmp/claude-0/-home-user/95fff3c4-43c8-5b0b-9d7b-75c96eb3ae8e/scratchpad'
OUT = os.environ.get('SFX_TAKES', os.path.join(SCRATCH, 'foley', 'takes'))
CLI = os.environ.get('AUDIOCPP_CLI', '/root/0xshug0/audio.cpp/build/linux-cpu-release/bin/audiocpp_cli')
MODEL = os.environ.get('SA_SFX_MODEL', '/root/.soundbox/models/audiocpp/Stable-Audio-3-Small-SFX-GGUF/'
                                       'stable-audio-3-small-sfx-q8_0.gguf')
THREADS = os.environ.get('AUDIOCPP_THREADS', '2')
STEPS, GUIDANCE = 8, 1.0
SR = 48000
ONSET_DB = -40.0
ONSET_HOLD = (3, 10)
PREROLL_S = 0.003
DECLICK_S = 0.002
FADE_OUT_S = 0.15
PEAK_DBFS = -1.0
FINISH = (f'48 kHz (soxr); cut {PREROLL_S * 1000:.0f} ms before the first 1 ms frame within {-ONSET_DB:.0f} dB of the '
          f'peak (held in {ONSET_HOLD[0]} of {ONSET_HOLD[1]} frames), {DECLICK_S * 1000:.0f} ms de-click; peak '
          f'{PEAK_DBFS:.0f} dBFS; {FADE_OUT_S:.2f} s raised-cosine fade-out; 24-bit stereo WAV')


def db(v):
    return float(20 * np.log10(max(float(v), 1e-12)))


def decode(path, resample=True):
    """any audio file -> float32 (n, 2), at 48 kHz (soxr) or at its own rate"""
    af = ['-af', f'aresample={SR}:resampler=soxr:precision=28'] if resample else []
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, *af, '-f', 'f32le', '-ac', '2', '-'], check=True,
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def encode(x, path):
    """float (n, 2) at 48 kHz -> 24-bit WAV, written beside the target and moved into place"""
    tmp = os.path.join(os.path.dirname(path), '.' + os.path.basename(path) + '.partial')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                    '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'pcm_s24le',
                    '-f', 'wav', tmp], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)
    os.replace(tmp, path)


def onset(x):
    """sample index of the first audible energy (see ONSET_*)"""
    fr = SR // 1000
    env = np.abs(x).max(axis=1)
    m = len(env) // fr
    fpk = env[:m * fr].reshape(m, fr).max(axis=1)
    loud = fpk >= fpk.max() * 10 ** (ONSET_DB / 20)
    need, span = ONSET_HOLD
    held = np.convolve(loud.astype(int), np.ones(span, int))[span - 1:]
    first = np.flatnonzero(loud & (held >= min(need, int(loud.sum()))))
    return int(first[0]) * fr if len(first) else 0


def finish(x, trim=True):
    cut = max(0, onset(x) - int(PREROLL_S * SR)) if trim else 0
    y = x[cut:].astype(np.float64)
    n = min(int(DECLICK_S * SR), len(y))
    y[:n] *= (0.5 - 0.5 * np.cos(np.pi * np.arange(n) / n))[:, None]
    gain = 10 ** (PEAK_DBFS / 20) / np.abs(y).max()
    y *= gain
    n = min(int(FADE_OUT_S * SR), len(y))
    y[len(y) - n:] *= (0.5 + 0.5 * np.cos(np.pi * np.arange(1, n + 1) / n))[:, None]
    return y, {'trimmed_ms': round(1000 * cut / SR, 1), 'gain_db': round(db(gain), 2),
               'length_s': round(len(y) / SR, 3)}


def take_path(tid, seed):
    return os.path.join(OUT, tid, f'{seed}.wav')


def load_records():
    p = os.path.join(OUT, 'takes.json')
    return json.load(open(p)) if os.path.exists(p) else {}


def save_records(rec):
    p = os.path.join(OUT, 'takes.json')
    tmp = p + '.partial'
    json.dump(rec, open(tmp, 'w'), indent=1, ensure_ascii=False)
    os.replace(tmp, p)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--only', help='comma-separated take ids')
    ap.add_argument('--seeds', help='comma-separated seeds (default: every seed in the plan)')
    ap.add_argument('--extra', help='JSON file of extra takes [{id,prompt,dur,seed}] (re-takes with new prompts)')
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    plan = json.load(open(PLAN))['takes']
    only = set(a.only.split(',')) if a.only else None
    seeds = {int(s) for s in a.seeds.split(',')} if a.seeds else None
    jobs = []
    for t in plan:
        if only and t['id'] not in only:
            continue
        for s in t['seeds']:
            if seeds and s not in seeds:
                continue
            if os.path.exists(take_path(t['id'], s)) and not a.force:
                continue
            jobs.append({'id': t['id'], 'prompt': t['prompt'], 'dur': t['dur'], 'seed': s})
    if a.extra:
        for e in json.load(open(a.extra)):
            if a.force or not os.path.exists(take_path(e['id'], e['seed'])):
                jobs.append(e)
    if not jobs:
        print('stable_sfx: nothing to make')
        return
    os.makedirs(OUT, exist_ok=True)
    rec = load_records()
    with tempfile.TemporaryDirectory(prefix='stable_sfx_', dir=os.path.join(SCRATCH, 'foley')) as tmp:
        reqs = [{'id': f"{j['id']}__{j['seed']}", 'text': j['prompt'], 'seed': j['seed'],
                 'duration_seconds': j['dur'], 'num_inference_steps': STEPS, 'guidance_scale': GUIDANCE} for j in jobs]
        rq = os.path.join(tmp, 'requests.json')
        json.dump({'requests': reqs}, open(rq, 'w'), indent=1)
        print(f'stable_sfx: {len(jobs)} takes in one audio.cpp session', flush=True)
        t0 = time.time()
        r = subprocess.run([CLI, '--task', 'gen', '--family', 'stable_audio', '--backend', 'cpu', '--threads', THREADS,
                            '--model', MODEL, '--request-sequence', rq, '--out-dir', os.path.join(tmp, 'raw'),
                            '--out-format', 'float32', '--metrics'], capture_output=True, text=True)
        wall = time.time() - t0
        walls = {}
        for ln in r.stdout.splitlines():
            if '.wall_ms=' in ln and ln.startswith('metrics['):
                walls[ln[8:ln.index(']')]] = float(ln.split('=')[1])
        if r.returncode:
            print('\n'.join((r.stdout + r.stderr).strip().splitlines()[-15:]), file=sys.stderr)
        for j in jobs:
            key = f"{j['id']}__{j['seed']}"
            raw = os.path.join(tmp, 'raw', key + '.wav')
            if not os.path.isfile(raw):
                print(f'{key}: no output', flush=True)
                continue
            native = decode(raw, resample=False)
            peak = float(np.abs(native).max())
            if peak < 10 ** (-70 / 20):
                print(f'{key}: near-silent ({db(peak):.0f} dBFS), rejected', flush=True)
                rec.setdefault(j['id'], {})[str(j['seed'])] = {'prompt': j['prompt'], 'dur': j['dur'],
                                                                 'rejected': 'near-silent'}
                continue
            y, info = finish(decode(raw))
            dst = take_path(j['id'], j['seed'])
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            encode(y, dst)
            rec.setdefault(j['id'], {})[str(j['seed'])] = {
                'prompt': j['prompt'], 'dur': j['dur'], 'seed': j['seed'], 'gen_s': round(walls.get(key, 0) / 1000, 1),
                'raw_peak_dbfs': round(db(peak), 2), 'clipped_samples': int((np.abs(native) >= 1.0).sum()), **info}
            print(f"{key} ok: {info['length_s']} s kept, cut {info['trimmed_ms']} ms, raw peak {db(peak):+.1f} dBFS",
                  flush=True)
        save_records(rec)
    doc = {'model': 'Stable Audio 3.0 Small SFX (q8_0 GGUF) via audio.cpp, CPU, --threads ' + THREADS,
           'steps': STEPS, 'guidance': GUIDANCE, 'finish': FINISH, 'wall_s': round(wall, 1)}
    print(json.dumps(doc))


if __name__ == '__main__':
    main()
