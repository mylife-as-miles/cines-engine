import re, sys, html
src = open(sys.argv[1], encoding='utf-8', errors='replace').read()
# walk tokens: headings text, img (src/alt), video src
tok = re.compile(r'<h[1-6][^>]*>(.*?)</h[1-6]>|<img\b([^>]*)>|<video\b([^>]*)>|<a\b[^>]*href="([^"]+)"', re.S|re.I)
last_h = ''
for m in tok.finditer(src):
    if m.group(1) is not None:
        t = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()
        if t: last_h = t[:90]
    elif m.group(2) is not None:
        a = m.group(2)
        s = re.search(r'\bsrc="([^"]+)"', a); al = re.search(r'\balt="([^"]*)"', a)
        s = s.group(1) if s else ''
        if 'wp-content/uploads' in s and 'elementor/google' not in s:
            s = re.sub(r'\?.*$', '', re.sub(r'https://i\d\.wp\.com/', 'https://', s))
            print(f'IMG  [{last_h}] alt="{al.group(1) if al else ""}" {s}')
    elif m.group(3) is not None:
        s = re.search(r'\bsrc="([^"]+)"', m.group(3))
        print(f'VID  [{last_h}] {s.group(1) if s else ""}')
