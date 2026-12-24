import wave, json, os, shutil, numpy as np
D='audio/vo/scratch/v2'; full=f'{D}/06_05_full.wav'
if not os.path.exists(full): shutil.copy2(f'{D}/06_05.wav',full)
w=wave.open(full); assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(24000,1,2); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64); w.close()
assert len(x)==256817
n=int(round(2.26*24000)); k=120; r=.5-.5*np.cos(np.pi*(np.arange(k)+.5)/k)
p,q=x[:n].copy(),x[n:].copy(); p[-k:]*=r[::-1]; q[:k]*=r
for f,y in (('06_05',p),('06_05t',q)):
    o=wave.open(f'{D}/{f}.wav','wb'); o.setparams((1,2,24000,0,'NONE','not compressed')); o.writeframes(np.round(y).astype(np.int16).tobytes()); o.close(); print(f,len(y),'samples',round(len(y)/24000,3),'s')
L=json.load(open(f'{D}/lines.json',encoding='utf-8')); T={e['id']:e for e in json.load(open('audio/vo/timing_v2.json'))}
i=[k for k,e in enumerate(L) if e['file']=='06_05.wav']; assert len(i)==1; i=i[0]; e=L[i]
assert e['duration']==10.701 and 'id' not in e
A,B=T['06.05'],T['06.05t']; assert e['text']==A['text']+' '+B['text'], (A['text'],B['text'])
cut=e['phonemes'].index(' ʃˌi spˈOk')
e2=dict(e)
e.update(text=A['text'],duration=round(len(p)/24000,3),pause_after=A['pause_after'],words=len(A['text'].split()),phonemes=e2['phonemes'][:cut])
new={}
for a,v in e2.items():
    new[a]=v
    if a=='index': new['id']='06.05t'
new.update(text=B['text'],file='06_05t.wav',duration=round(len(q)/24000,3),pause_after=B['pause_after'],words=len(B['text'].split()),phonemes=e2['phonemes'][cut+1:])
L.insert(i+1,new)
print('timing words',A.get('words'),B.get('words'),'dur',A['dur'],B['dur'])
json.dump(L,open(f'{D}/lines.json.tmp','w',encoding='utf-8'),indent=1,ensure_ascii=False); os.replace(f'{D}/lines.json.tmp',f'{D}/lines.json')
