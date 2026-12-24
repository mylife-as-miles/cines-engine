import json, wave, numpy as np, sys, hashlib
root='/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/'
outwav, outtim = sys.argv[1], sys.argv[2]
L=json.load(open(root+'scratch/lines.json'))
chunks=[]; tim=[]; pos=0
for l in L:
    w=wave.open(root+'scratch/'+l['file']); a=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')
    tim.append({'id':f"{l['chapter']}.{l['index']:02d}",'t0':round(pos/24000,3),'dur':round(len(a)/24000,3),'pause_after':l['pause_after'],'words':l['words'],'text':l['text']})
    p=np.zeros(int(round(l['pause_after']*24000)),dtype='<i2'); chunks+=[a,p]; pos+=len(a)+len(p)
o=wave.open(outwav,'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(24000); o.writeframes(np.concatenate(chunks).tobytes()); o.close()
json.dump(tim,open(outtim,'w'),indent=1,ensure_ascii=False)
print('samples',pos,pos/24000)
