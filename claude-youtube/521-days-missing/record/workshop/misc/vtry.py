import numpy as np, soundfile as sf, sys, json
from kokoro import KModel, KPipeline
from faster_whisper import WhisperModel
O=sys.argv[1]
text='Prosecutors allege he had met the girl through a social media application, offered her money connected to traveling to Oregon, and drove into Utah to pick her up.'
model=KModel(repo_id='hexgrad/Kokoro-82M').eval(); pipe=KPipeline(lang_code='a',model=model,repo_id='hexgrad/Kokoro-82M')
asr=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2)
V={'v0':'[allege](/əlˈɛʤ/)','v1':'[allege](/əlˈɛdʒ/)','v2':'[allege](/ʌlˈɛʤ/)','v3':'[allege](/əlˈɛʤ/) ','v4':'[allege](/əlˌɛʤ/)','v5':'[allege](/ɐlˈɛʤ/)'}
for k,rep in V.items():
    say=text.replace('allege',rep).replace('Oregon','[Oregon](/ˈɔɹɪɡən/)')
    if k=='v3': say=say.replace(rep+' he', '[allege he](/əlˈɛʤ hi/)').replace('  ',' ')
    parts=[];ph=[]
    for r in pipe(say,voice='am_michael',speed=1.0,split_pattern=None):
        parts.append(r.audio.numpy()); ph.append(r.phonemes)
    a=np.concatenate(parts)
    x=np.interp(np.arange(0,len(a),1.5),np.arange(len(a)),a).astype(np.float32)
    segs,_=asr.transcribe(x,word_timestamps=True,language='en',beam_size=5,vad_filter=False,condition_on_previous_text=False)
    ws=[(w.word.strip(),round(w.start,2),round(w.end,2)) for s in segs for w in s.words][:5]
    print(k,ph[0][:40],ws,flush=True)
    sf.write(f'{O}/try_{k}.wav',a,24000,subtype='PCM_16')
