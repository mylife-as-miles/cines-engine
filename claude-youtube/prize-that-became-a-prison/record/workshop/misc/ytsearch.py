import sys,re,json,urllib.parse
s=open(sys.argv[1],encoding='utf-8').read()
m=re.search(r'var ytInitialData = (\{.*?\});</script>',s)
if not m:
    print("no data"); sys.exit()
d=json.loads(m.group(1))
out=[]
def walk(o):
    if isinstance(o,dict):
        if 'videoRenderer' in o:
            v=o['videoRenderer']
            title=''.join(r.get('text','') for r in v.get('title',{}).get('runs',[]))
            ch=''.join(r.get('text','') for r in v.get('ownerText',{}).get('runs',[]))
            pub=v.get('publishedTimeText',{}).get('simpleText','')
            ln=v.get('lengthText',{}).get('simpleText','')
            out.append((v['videoId'],title,ch,pub,ln))
        for k in o.values(): walk(k)
    elif isinstance(o,list):
        for k in o: walk(k)
walk(d)
for x in out: print(' | '.join(x))
