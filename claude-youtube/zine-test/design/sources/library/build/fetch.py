"""Fetch item metadata + image for picks. Usage: fetch.py picks.json
picks: [{"id": "tel_wall", "src": "loc"|"nasa", "src_id": "...", "tags": [...]}, ...]
Writes LIB/orig/<id>.jpg (max side 1600) and LIB/meta/<id>.json. Skips LoC items without
'No known restrictions on publication'."""
import json, sys, os, time, io, urllib.parse, urllib.request
from PIL import Image
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {'User-Agent': 'zine-library-builder/0.1'}
os.makedirs(f'{LIB}/orig', exist_ok=True); os.makedirs(f'{LIB}/meta', exist_ok=True)

def get(url, binary=False, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                b = r.read()
            return b if binary else json.loads(b)
        except Exception as e:
            last = e; time.sleep(3 + 5 * i)
    print('FAIL', url, last, file=sys.stderr); return None

def save_img(b, out):
    im = Image.open(io.BytesIO(b)); im.load()
    im = im if im.mode == 'L' else im.convert('RGB')
    im.thumbnail((1600, 1600), Image.LANCZOS)
    im.save(out, quality=92)
    return im.size

def do_loc(p):
    d = get(f"https://www.loc.gov/item/{p['src_id']}/?fo=json")
    if not d: return None
    it = d['item']
    adv = it.get('rights_advisory') or ''
    adv = adv if isinstance(adv, str) else ' '.join(adv)
    if 'No known restrictions on publication' not in adv:
        print('REJECT rights', p['id'], p['src_id'], repr(adv[:120])); return None
    files = d['resources'][0]['files'][0] if d.get('resources') else []
    urls = [f['url'] for f in files]
    best = None
    # prefer IIIF master (u.tif) at 1600, else largest service jpeg
    for u in urls:
        if u.endswith('u.tif') and '/master/' in u:
            path = u.split('/storage-services/master/')[1][:-4]
            base = 'https://tile.loc.gov/image-services/iiif/master:' + path.replace('/', ':')
            info = get(base + '/info.json')
            if info:
                W, H = info['width'], info['height']
                w = min(1600, W) if W >= H else round(min(1600, H) * W / H)
                best = base + ('/full/full/0/default.jpg' if max(W, H) <= 4200 else f'/full/{w},/0/default.jpg')
            break
    b = get(best, binary=True, tries=2) if best else None
    if not b and best:
        best = best.rsplit('/full/', 1)[0] + '/full/full/0/default.jpg'
        b = get(best, binary=True, tries=2)
    if not b:
        jp = [f for f in files if f.get('mimetype') == 'image/jpeg']
        jp.sort(key=lambda f: f.get('width', 0))
        if not jp: print('NOIMG', p['id']); return None
        best = jp[-1]['url']; b = get(best, binary=True)
    size = save_img(b, f"{LIB}/orig/{p['id']}.jpg")
    meta = {'id': p['id'], 'archive': 'Library of Congress', 'title': it.get('title'),
            'url': f"https://www.loc.gov/item/{p['src_id']}/", 'date': it.get('date') or '',
            'created_published': it.get('created_published'), 'rights': adv.strip(),
            'collection': it.get('source_collection') or '',
            'call_number': it.get('call_number'), 'image_source': best, 'w': size[0], 'h': size[1], 'tags': p['tags']}
    return meta

def do_nasa(p):
    d = get('https://images-api.nasa.gov/search?' + urllib.parse.urlencode({'nasa_id': p['src_id'], 'media_type': 'image'}))
    items = (d or {}).get('collection', {}).get('items', [])
    if not items: print('NOTFOUND', p['id']); return None
    dd = items[0]['data'][0]
    desc = (dd.get('description') or '') + ' ' + (dd.get('description_508') or '')
    if 'copyright' in desc.lower() or '©' in desc or 'getty' in desc.lower():
        print('REJECT nasa copyright mention', p['id'], p['src_id']); return None
    a = get(f"https://images-api.nasa.gov/asset/{urllib.parse.quote(p['src_id'])}")
    hrefs = [x['href'] for x in (a or {}).get('collection', {}).get('items', [])]
    pick = None
    for suf in ('~large.jpg', '~orig.jpg', '~medium.jpg', '~large.png', '~orig.png'):
        for h in hrefs:
            if h.lower().endswith(suf):
                pick = h; break
        if pick: break
    if not pick: print('NOIMG', p['id'], hrefs[:5]); return None
    pick = pick.replace('http://', 'https://').replace(' ', '%20')
    b = get(pick, binary=True)
    size = save_img(b, f"{LIB}/orig/{p['id']}.jpg")
    meta = {'id': p['id'], 'archive': 'NASA', 'title': dd.get('title'),
            'url': f"https://images.nasa.gov/details/{urllib.parse.quote(p['src_id'])}", 'date': (dd.get('date_created') or '')[:10],
            'rights': 'NASA image; NASA media are not subject to copyright in the United States (NASA Images and Media Usage Guidelines). No copyright notice in the record.',
            'center': dd.get('center'), 'nasa_id': p['src_id'], 'image_source': pick, 'w': size[0], 'h': size[1], 'tags': p['tags']}
    return meta

if __name__ == '__main__':
    picks = json.load(open(sys.argv[1]))
    for p in picks:
        if os.path.exists(f"{LIB}/meta/{p['id']}.json") and '--force' not in sys.argv:
            continue
        m = do_loc(p) if p['src'] == 'loc' else do_nasa(p)
        if m:
            json.dump(m, open(f"{LIB}/meta/{p['id']}.json", 'w'), indent=1)
            print('OK', p['id'], m['w'], m['h'], m['title'][:60], '|', m['rights'][:50])
        time.sleep(1.5)
