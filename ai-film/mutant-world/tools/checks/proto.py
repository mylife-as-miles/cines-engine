import sys
sys.path.insert(0, '/home/user/cines-engine/ai-film/mutant-world/audio')
import numpy as np
import build_mix as bm
SR = 48000
U='/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/'
A, B = U+'05154c77-412578.mp4', U+'03d11457-413271.mp4'
na, nb = 1081, 1081
b0 = na / 24
orig = bm.build_original(A, B)
n1 = len(orig)
bed1 = bm.wind_bed(n1)
auto1 = bm.automation(n1, bm.bed_points(b0))
w1 = bed1 * auto1[:, None]
g = bm.lin(bm.lufs(orig) - 14.0 - bm.lufs(w1))
tp = bm.true_peak_db(orig + w1 * g)
trim = bm.lin(min(0.0, -2.0 - tp))
G = g * trim
print('g dB', bm.db(g), 'trim dB', bm.db(trim), 'G dB', bm.db(G))
print('auto1 at end dB', bm.db(auto1[-1]), 'bed points end', bm.bed_points(b0)[-2:])
x0 = int(89.0 * SR); j = n1
def r(x): return bm.db(np.sqrt(np.mean(bm.mono(x) ** 2)))
print('bed1 local RMS (unit bed, dB) 88-89:', r(bed1[int(88*SR):x0]), '89-90:', r(bed1[x0:int(90*SR)]), '86-90.08', r(bed1[int(86*SR):]))
print('part1 wind abs dBFS RMS 85-90.08 (G*auto):', r((w1 * G)[int(85*SR):]))
n_film = round(3226 / 24 * SR)
n2 = n_film - x0
for seed in (8, 9, 10, 23, 71, 107):
    bed2 = bm.wind_bed(n2, seed=seed)
    print(f'seed {seed}: 89-90 {r(bed2[:SR]):6.2f}  first 2 s {r(bed2[:2*SR]):6.2f}  whole {r(bed2):6.2f}  '
          f'spread of 0.5 s RMS {np.ptp([r(bed2[i:i+SR//2]) for i in range(0, n2 - SR//2, SR//2)]):.1f} dB')
