import sys, os, re, subprocess, numpy as np, soundfile as sf
RAW, THEME, DST = sys.argv[1], sys.argv[2], sys.argv[3]
SR = 48000
def loud(y):
    tmp = os.path.join(RAW, '_m.wav'); sf.write(tmp, y, SR)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    os.remove(tmp)
    I = float(re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', r)[-1]) if re.findall(r'I:\s+(-?[\d.]+) LUFS', r) else -70
    st = [float(x) for x in re.findall(r'S:\s*(-?[\d.]+)', r)]
    return I, max(st) if st else I
def zc(y, i, direction=1):
    m = y.mean(axis=1)
    for _ in range(2000):
        if not (0 < i < len(m) - 1) or m[i] == 0 or np.sign(m[i]) != np.sign(m[i + 1]): break
        i += direction
    return i
def trim(y, thr_db=-60, pre=0.01):
    a = np.abs(y).max(axis=1); env = np.convolve(a, np.ones(480) / 480, 'same')
    on = np.where(a > 10 ** (-40 / 20))[0][0]
    on = max(0, on - int(pre * SR))
    off = np.where(env > 10 ** (thr_db / 20))[0][-1]
    return on, off
def fades(y, fi=0.004, fo=0.4):
    y = y.copy(); n = int(fi * SR); y[:n] *= np.linspace(0, 1, n)[:, None]
    n = min(int(fo * SR), len(y)); y[-n:] *= (np.cos(np.linspace(0, np.pi, n)) * 0.5 + 0.5)[:, None]
    return y
def norm(y, target=-16.0, peak_db=-3.0):
    I, S = loud(y)
    lv = S if S > -70 else I   # short-term max (integrated when the clip is under 3 s)
    g = target - lv
    pk = 20 * np.log10(np.abs(y).max())
    g = min(g, peak_db - pk)
    y = y * 10 ** (g / 20)
    I2, S2 = loud(y)
    return y, I2, S2, 20 * np.log10(np.abs(y).max())
out = []
specs = {'button': 'sting_button_brass_hits_Eb.wav', 'wahwah': 'sting_wahwah_trombone_deflate.wav',
         'dundun': 'sting_dun_dun_DUN_dark_reveal_Cm.wav', 'mutetag': 'sting_muted_trumpet_cheeky_tag_Eb.wav',
         'transition': 'sting_swing_transition_Eb_to_Ab.wav', 'rollhit': 'sting_snare_roll_brass_hit_Eb.wav'}
for k, name in specs.items():
    y, sr = sf.read(os.path.join(RAW, k + '_raw.wav')); assert sr == SR
    if y.ndim == 1: y = np.stack([y, y], 1)
    a, b = trim(y)
    y = fades(y[a:b], fo=0.35)
    y, I, S, pk = norm(y)
    sf.write(os.path.join(DST, name), y.astype(np.float32), SR, subtype='PCM_24'); out.append((name, len(y) / SR, I, S, pk))
# theme cuts from the Lyria song (decode to 48k stereo)
tw = os.path.join(RAW, 'theme48.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', THEME, '-ac', '2', '-ar', str(SR), tw], check=True)
th, _ = sf.read(tw)
for name, t0, t1, fo in [('sting_theme_final_hit_ring.wav', 52.10, 55.85, 0.8),                          ('sting_theme_brass_stab_short.wav', 49.62, 51.25, 0.5)]:
    i0 = zc(th, int(t0 * SR)); i1 = zc(th, int(t1 * SR))
    y = fades(th[i0:i1], fi=0.003, fo=fo)
    y, I, S, pk = norm(y)
    sf.write(os.path.join(DST, name), y.astype(np.float32), SR, subtype='PCM_24'); out.append((name, len(y) / SR, I, S, pk))
os.remove(tw)
for o in out: print("%-42s %5.2fs  I %6.1f  Smax %6.1f  peak %5.1f" % o)
