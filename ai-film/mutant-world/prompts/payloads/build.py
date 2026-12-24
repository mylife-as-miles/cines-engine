import json, re, sys, os
os.chdir(sys.argv[1])
A=json.load(open('take_A.json')); B=json.load(open('take_B_src.json'))
g,ga=B['global_locks'],A['global_locks']
for k in ['style','background']: g[k]=ga[k]
for k in ['LUCY','GAKU']: g['identities'][k]=ga['identities'][k]
for k in ['palette','layout_and_timing','grammar']: B['colour_key'][k]=A['colour_key'][k]
B['voice_dna']=A['voice_dna']; B['animation_locks']=A['animation_locks']
assert 'COPY' not in json.dumps(B)
bad=re.compile(r'\b(camera|mm|fisheye|dolly|push-in|tracking|close-up|wide shot|focus|zoom|shot|film|depth of field|look into)\b',re.I)
for name,d in [('A',A),('B',B)]:
    json.dump(d,open(f'take_{name}_send.json','w'),ensure_ascii=False,indent=1)
    t=d['timeline']; s=json.dumps(d,ensure_ascii=False)
    assert t[0]['seconds'][0]==0 and t[-1]['seconds'][1]==45
    for a,b in zip(t,t[1:]): assert a['seconds'][1]==b['seconds'][0]
    for w in t:
        lo,hi=w['seconds']; assert hi-lo>=1.25,(w['cut'])
        for dl in w.get('dialogue',[]): assert lo<=dl['at']<dl['until']<=hi
        nums=[float(x) for x in re.findall(r'\b(\d{1,2}\.\d{2})\b', w['acting']+' '+w.get('sfx','')+' '+w['layout'])]
        out=[x for x in nums if not (lo<=x<=hi)]
        assert not out,(name,w['cut'],out)
    assert int(d['format'].split()[0])==len(t)
    f=open(f'take_{name}_send.json').read()
    print(name,len(t),'cuts; chars',len(f),'words',len(s.split()),'jargon outside negatives:',[m.group(0) for m in bad.finditer(s)])
# tidy: one-line time windows, two decimals, one-line dialogue entries
for name in 'AB':
    p=f'take_{name}_send.json'; s=open(p).read()
    s=re.sub(r'"seconds": \[\s*([\d.]+),\s*([\d.]+)\s*\]', lambda m: f'"seconds": [{float(m[1]):.2f}, {float(m[2]):.2f}]', s)
    s=re.sub(r'"(at|until)": ([\d.]+)', lambda m: f'"{m[1]}": {float(m[2]):.2f}', s)
    s=re.sub(r'\{\n\s+("at": [^\n]+)\n\s+("until": [^\n]+)\n\s+("who": [^\n]+)\n\s+("line": [^\n]+)\n\s+("delivery": [^\n]+)\n\s+\}', lambda m: '{ '+' '.join(m.groups())+' }', s)
    json.loads(s); open(p,'w').write(s)
    print(name,'tidied chars',len(s))
