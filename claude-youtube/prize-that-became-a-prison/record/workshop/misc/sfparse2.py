import sys,json,re
t=json.load(open(sys.argv[1]))['items'][0]['text']
parts=t.split('{"uri":"https:\\/\\/api.sketchfab.com\\/v3\\/models\\/')[1:]
def g(p,k,default=''):
    m=re.search(r'"%s":("(?:[^"\\]|\\.)*"|[^,}\]]+)'%k,p)
    return m.group(1).strip('"') if m else default
for p in parts:
    uid=p[:32]
    name=g(p,'name')
    tags=re.findall(r'"slug":"([^"]+)"',p.split('"categories"')[0])
    ai='[AI]' if any(x in tags for x in ['ai','meshy','createdwithai','tripo','ai-generated','aigenerated','tripo3d','hunyuan3d']) else ''
    lic=re.search(r'"license":\{[^}]*"label":"([^"]+)"',p) or re.search(r'"license":"?([^",}]+)',p)
    lic=lic.group(1) if lic else '?'
    user=re.search(r'"username":"([^"]+)"',p)
    print(f"{uid} | {name[:48]} | {user.group(1) if user else '?'} | {lic} | faces={g(p,'faceCount')} | anim={g(p,'animationCount')} {ai} | {','.join(tags[:7])}")
