"""python tonec.py A.wav B.wav ... -> 1/3 octave tone of each against the narrator, and noise in the quietest 5 % of 50 ms windows"""
import sys; sys.path.insert(0,sys.path[0])
from meas import *
Q='/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/scratch/v2'
nar=np.concatenate([load(f'{Q}/{t}.wav') for t in ('02_07','02_08','06_04','06_05','08_01','08_02','08_04','08_05')]); nb,_=bands(nar)
print(f"{'':22s}"+' '.join(f'{b:>5d}' for b in B[4:]))
print(f"{'narrator (absolute)':22s}"+' '.join(f'{q:5.1f}' for q in nb[4:]))
for f in sys.argv[1:]:
    x=load(f); v,_=bands(x); s,_=speech(x); L=np.array([rmsdb(x[k:k+2400]) for k in range(1200,len(x)-3600,480)])
    print(f'{f.split("/")[-1][:-4]:22s}'+' '.join(f'{q:+5.1f}' for q in (v-nb)[4:])+f'   speech {s:.1f}, quietest 50 ms {np.percentile(L,2):.0f}, 10 % {np.percentile(L,10):.0f}')
