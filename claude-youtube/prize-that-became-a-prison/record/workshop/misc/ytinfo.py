import sys, re, json, urllib.request
def get(url, data=None, headers=None):
    h={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36','Accept-Language':'en-US,en;q=0.9','Cookie':'CONSENT=YES+1'}
    if headers: h.update(headers)
    req=urllib.request.Request(url, data=data, headers=h)
    return urllib.request.urlopen(req, timeout=30).read().decode('utf-8','replace')
for vid in sys.argv[1:]:
    h=get('https://www.youtube.com/watch?v='+vid)
    m=re.search(r'ytInitialPlayerResponse\s*=\s*(\{.*?\});(?:var|</script>)', h, re.S)
    if not m: print(vid,'no player response'); continue
    p=json.loads(m.group(1))
    vd=p.get('videoDetails',{}); mf=p.get('microformat',{}).get('playerMicroformatRenderer',{})
    print('=====',vid)
    print('title:',vd.get('title')); print('channel:',vd.get('author'), vd.get('channelId')); print('length s:',vd.get('lengthSeconds'),'views:',vd.get('viewCount'))
    print('publish:',mf.get('publishDate'),'upload:',mf.get('uploadDate'), 'live:', mf.get('liveBroadcastDetails'))
    print('desc:',(vd.get('shortDescription') or '')[:1500])
    caps=p.get('captions',{}).get('playerCaptionsTracklistRenderer',{}).get('captionTracks',[])
    for c in caps: print('cap:',c.get('languageCode'),c.get('kind'),c.get('baseUrl')[:200])
    print('playability:',p.get('playabilityStatus',{}).get('status'))
    fmts=p.get('streamingData',{}).get('adaptiveFormats',[])+p.get('streamingData',{}).get('formats',[])
    for f in fmts:
        if f.get('itag') in (18,22,137,140,251,136,398,399):
            print('fmt',f.get('itag'),f.get('mimeType','')[:30],f.get('qualityLabel'),f.get('contentLength'))
    # chapters from description handled by reading desc
