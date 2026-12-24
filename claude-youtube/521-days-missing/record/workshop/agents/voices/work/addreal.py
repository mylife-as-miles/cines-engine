import json, os, wave
D='audio/vo/scratch/v2'; BK='$WORK/agents/voices/lines_before2.json'
L=json.load(open(f'{D}/lines.json',encoding='utf-8')); T=json.load(open('audio/vo/timing_v2.json'))
WHO={'02.07r':("the girl's mother",'news clip a (17.85, 26.29, 47.20 s)'),'06.04r':('the other player','KUTV, 74.083 s (webcam)'),'06.05r':("the other player's mother",'NBC, 18.53 s (kitchen)'),
     '08.01r':("the other player's mother",'KUTV, 170.16 s (webcam)'),'08.02r':("the other player's mother",'KOAA, 103.06 s (kitchen)'),'08.04r':('the other player','KOAA, 117.975 s (kitchen; 4 frames of a breath out at 4.97 s)')}
def lid(x): return x.get('id') or f"{int(str(x['chapter'])[:2]):02d}.{int(x['index']):02d}"
have={lid(x):x for x in L if lid(x) not in WHO}; out=[]
for t in T:
    i=t['id']
    if i in WHO:
        a=have[i[:5]]; f=i.replace('.','_')+'.wav'
        out.append({'chapter':a['chapter'],'index':a['index'],'id':i,'real':True,'text':t['text'],'file':f,'duration':t['dur'],'pause_after':t['pause_after'],'words':len(t['text'].split()),'voice':'real: '+WHO[i][0],'source':WHO[i][1]})
    else: out.append(have[i])
assert {lid(x) for x in out}==set(have)|set(WHO), 'an entry would be lost'
json.dump(out,open(f'{D}/lines.json.tmp','w',encoding='utf-8'),indent=1,ensure_ascii=False); os.replace(f'{D}/lines.json.tmp',f'{D}/lines.json')
O=json.load(open(f'{D}/lines.json',encoding='utf-8')); B=json.load(open(BK,encoding='utf-8'))
print(len(B),'->',len(O),'entries; narrator entries unchanged:',[x for x in O if not x.get('real')]==B)
bad=[(x['file'],wave.open(f"{D}/{x['file']}").getnframes()/24000,x['duration']) for x in O if abs(wave.open(f"{D}/{x['file']}").getnframes()/24000-x['duration'])>.0011]; print('durations that differ from the files:',bad or 'none')
