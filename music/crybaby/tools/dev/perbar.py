import re
L=open('heads2.txt').read().split('\n'); cur=None; out=[]
for l in L:
    m=re.match(r'=== bar (\d+): barlines at x \[(.*)\]',l)
    if m:
        b0=int(m[1]); bls=[int(v) for v in m[2].split(',')]; continue
    m=re.match(r'\s+x\s*(\d+) ([RL]): bass\[(.*)\]  treble\[(.*)\]  w(\d+)',l)
    if not m: continue
    x=int(m[1]); s=m[2]; bi=sum(1 for v in bls if v<x); bar=b0+bi
    if x<140: continue
    out.append((bar,s,x,m[3],m[4],int(m[5])))
import collections
d=collections.defaultdict(list)
for bar,s,x,bn,tn,w in out: d[(bar,s)].append((x,bn,tn,w))
for bar in sorted({k[0] for k in d}):
    for s in 'RL':
        ev=d.get((bar,s),[])
        print(f'{bar:2d}{s} '+'  '.join(f'{bn}|{tn}'+('W' if w>16 else '') for x,bn,tn,w in ev))
