import sys,re,json,html
t=open(sys.argv[1],encoding="utf-8",errors="replace").read()
print("length",len(t)); 
for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>',t,re.S):
    try: d=json.loads(m.group(1))
    except Exception as e: print("ld err",e); continue
    for x in (d if isinstance(d,list) else [d]):
        print("LD",json.dumps({k:(v if len(json.dumps(v))<900 else json.dumps(v)[:900]) for k,v in x.items() if k in("@type","headline","datePublished","dateModified","author","image","video","contentUrl","embedUrl","thumbnailUrl","duration","name","description","uploadDate")})[:2500])
b=re.sub(r'<(script|style|noscript|svg)[^>]*>.*?</\1>',' ',t,flags=re.S); 
ps=[re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',p))).strip() for p in re.findall(r'<(?:p|h1|h2|figcaption|blockquote)[^>]*>(.*?)</(?:p|h1|h2|figcaption|blockquote)>',b,re.S)]
for p in ps:
    if len(p)>25: print("-",p[:900])
u=sorted(set(re.findall(r'https?:[^"\'\s<>\\]+?\.(?:mp4|m3u8|mov)[^"\'\s<>\\]*',t.replace("\\/","/")))); print("VIDEO",*u[:30],sep="\n  ")
