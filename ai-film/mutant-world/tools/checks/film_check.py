import sys, json, io
sys.path.insert(0, '/home/user/cines-engine/ai-film/mutant-world/audio')
import numpy as np, soundfile as sf
import build_mix as bm
SR = 48000
U='/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/'
A, B, A2 = U+'05154c77-412578.mp4', U+'03d11457-413271.mp4', U+'dcc3df06-413734.mp4'
P1 = '/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/mw_sound/MW_part1_original_wind.wav'
join_fade = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
outpath = sys.argv[2] if len(sys.argv) > 2 else None
out, st, wind = bm.build_original_wind_film(A, B, A2, join_fade=join_fade)
print(json.dumps(st))
n1 = 4324000
# quantise as the file will be
buf = io.BytesIO(); sf.write(buf, out, SR, subtype='PCM_24', format='WAV'); buf.seek(0)
q, _ = sf.read(buf, dtype='float64', always_2d=True)
d, _ = sf.read(P1, dtype='float64', always_2d=True)
i0 = int(89.0 * SR)
diff = q[:n1] - d
print('part1 0-89.000 s: max abs diff', np.abs(diff[:i0]).max(), 'identical:', np.array_equal(q[:i0], d[:i0]))
dd = diff[i0:]
print('89.0-90.083: max abs diff', np.abs(dd).max(), 'diff RMS dBFS', bm.db(np.sqrt(np.mean(dd**2))),
      'part1 RMS there', bm.db(np.sqrt(np.mean(d[i0:]**2))))
# per-0.5 s table over A2: take vs wind
take2 = q[n1:] - wind[n1:]
h = SR // 2
rows, worst = [], (99, None)
for i in range(0, len(take2), h):
    t = i / SR
    tr = bm.db(np.sqrt(np.mean(bm.mono(take2[i:i+h])**2)))
    wr = bm.db(np.sqrt(np.mean(bm.mono(wind[n1+i:n1+i+h])**2)))
    rows.append(f'{t:5.1f} {tr:6.1f} {wr:6.1f} {tr-wr:5.1f}')
    if tr - wr < worst[0]: worst = (tr - wr, t)
print('A2 t | take dBFS | wind dBFS | margin')
for k in range(0, len(rows), 4): print('   ||   '.join(rows[k:k+4]))
print('smallest margin', worst)
# wind continuity: 0.5 s RMS of the wind stem 85-95 s film
print('wind stem 0.5 s RMS around the join (film t):')
print('  '.join(f'{t:.1f}:{bm.db(np.sqrt(np.mean(bm.mono(wind[int(t*SR):int((t+0.5)*SR)])**2))):.1f}' for t in np.arange(84.0, 96.0, 0.5)))
print('wind RMS 85.0-89.0', bm.db(np.sqrt(np.mean(bm.mono(wind[85*SR:89*SR])**2))), ' A2 3.0-13.0', bm.db(np.sqrt(np.mean(bm.mono(wind[n1+3*SR:n1+13*SR])**2))),
      ' A2 15-25', bm.db(np.sqrt(np.mean(bm.mono(wind[n1+15*SR:n1+25*SR])**2))))
# brightness of the wind either side: share of energy above 300 Hz
def bright(x):
    m = bm.mono(x); return bm.db(np.sqrt(np.mean(bm.bp(m, 300, None, 2)**2)) / np.sqrt(np.mean(m**2)))
print('wind share >300 Hz (dB): part1 80-89', round(bright(wind[80*SR:89*SR]), 2), ' A2 3-13', round(bright(wind[n1+3*SR:n1+13*SR]), 2))
# click at the join
m = bm.mono(q)
step = np.abs(np.diff(q[n1-200:n1+200], axis=0)).max(1)
print('sample step at join (n1-1 -> n1):', np.abs(q[n1] - q[n1-1]).max(), ' max step in +-200 samples', step.max(),
      ' median step', np.median(step))
# B's own end at 4323128
jb = 4323128
print('step at B end (', jb / SR, 's):', np.abs(q[jb] - q[jb-1]).max())
hp = bm.bp(m[n1 - SR:n1 + SR], 3000, None, 4)
e = np.abs(hp).reshape(-1, 48).max(1)                       # 1 ms peak envelope
c = len(e) // 2
print('HP>3k 1 ms peak env dB at join -3..+3 ms:', [round(bm.db(v), 1) for v in e[c-3:c+4]],
      ' median of the second around:', round(bm.db(np.median(e)), 1), ' max outside +-5 ms:', round(bm.db(max(e[:c-5].max(), e[c+5:].max())), 1))
cb = c - (n1 - jb) // 48
print('HP>3k at B end:', [round(bm.db(v), 1) for v in e[cb-3:cb+4]])
if outpath:
    sf.write(outpath, out, SR, subtype='PCM_24')
    print('wrote', outpath)
