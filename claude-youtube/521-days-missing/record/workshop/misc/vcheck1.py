import json, wave, os, sys
root='/home/user/cines-engine/claude-youtube/521-days-missing/'
L=json.load(open(root+'audio/vo/scratch/lines.json'))
S=json.load(open(root+'design/script/script.json'))
T=json.load(open(root+'audio/vo/timing_scratch.json'))
sl=[(l['id'],l['text']) for c in S['chapters'] for l in c['lines']]
print('script lines',len(sl),'vo lines',len(L),'timing',len(T) if isinstance(T,list) else type(T))
bad=0
for (sid,st),l in zip(sl,L):
    vid=f"{l['chapter']}.{l['index']:02d}"
    if vid!=sid or st!=l['text']: print('TEXT/ID DIFF',sid,vid); print(' S:',st); print(' V:',l['text']); bad+=1
    p=root+'audio/vo/scratch/'+l['file']
    if not os.path.exists(p): print('MISSING',p); bad+=1; continue
    w=wave.open(p); d=w.getnframes()/w.getframerate()
    if abs(d-l['duration'])>0.0015: print('DUR DIFF',l['file'],d,l['duration']); bad+=1
    if (w.getframerate(),w.getnchannels(),w.getsampwidth())!=(24000,1,2): print('FMT',l['file'],w.getparams())
print('bad',bad)
# timing
Tl=T if isinstance(T,list) else T.get('lines')
print(json.dumps(Tl[0])[:300])
w=wave.open(root+'audio/vo/scratch/narration.wav'); N=w.getnframes(); sr=w.getframerate(); print('narration',N/sr,sr,w.getnchannels())
t=0; mx=0
for e,l in zip(Tl,L):
    if e['text']!=l['text'] or abs(e['dur']-l['duration'])>0.0015: print('TIMING TEXT/DUR',e['id'])
    mx=max(mx,abs(e['t0']-t))
    t=e['t0']+e['dur']+e['pause_after']
print('max t0 drift',mx,'end',t)
# word count totals
print('words sum',sum(l['words'] for l in L))
