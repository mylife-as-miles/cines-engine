"""run a list of Stable Audio takes one at a time (cached): python sa_batch.py plan.json outdir"""
import json, os, subprocess, sys, time
CLI = '/root/0xshug0/audio.cpp/build/linux-cpu-release/bin/audiocpp_cli'
M = {'sfx': '/root/.soundbox/models/audiocpp/Stable-Audio-3-Small-SFX-GGUF/stable-audio-3-small-sfx-q8_0.gguf',
     'music': '/root/.soundbox/models/audiocpp/Stable-Audio-3-Small-Music-GGUF/stable-audio-3-small-music-q8_0.gguf'}
plan = json.load(open(sys.argv[1])); out = sys.argv[2]
for p in plan:
    path = os.path.join(out, p['name'] + '.f32.wav')
    if os.path.exists(path):
        continue
    t0 = time.time(); tmp = path + '.partial.wav'
    r = subprocess.run([CLI, '--task', 'gen', '--family', 'stable_audio', '--model', M[p['model']], '--backend', 'cpu',
                        '--threads', '2', '--text', p['prompt'], '--out', tmp, '--num-inference-steps', '8',
                        '--guidance-scale', '1.0', '--duration-seconds', '%.3f' % p['dur'], '--seed', str(p['seed']),
                        '--out-format', 'float32'], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if r.returncode or not os.path.exists(tmp):
        print('FAIL', p['name'], (r.stdout + r.stderr)[-800:], flush=True); continue
    os.replace(tmp, path)
    print('ok %s %.0fs' % (p['name'], time.time() - t0), flush=True)
