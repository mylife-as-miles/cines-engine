import sys,json
d=json.load(open(sys.argv[1]))
t=d['items'][0]['text']
i=t.find('{"cursors"')
if i<0: i=t.find('{')
raw=t[i:]
try:
    j=json.loads(raw)
except Exception as e:
    print("PARSE FAIL",e,len(raw)); sys.exit()
res=j.get('results',[])
if len(sys.argv)>2 and sys.argv[2]=='keys' and res: print(sorted(res[0].keys()))
for r in res:
    tags=[x['slug'] for x in r.get('tags',[])]
    ai='AI' if any(x in tags for x in ['ai','meshy','createdwithai','tripo','ai-generated','aigenerated']) else ''
    lic=r.get('license')
    lic=lic.get('label') if isinstance(lic,dict) else lic
    print(f"{r['uid']} | {r['name'][:50]} | {r.get('user',{}).get('username')} | lic={lic} | faces={r.get('faceCount')} | dl={r.get('isDownloadable')} | anim={r.get('animationCount')} | price={r.get('price')} {ai} | {','.join(tags[:8])}")
