import re, sys, json, html
for f in sys.argv[1:]:
    t = open(f, encoding="utf-8", errors="replace").read()
    print("=" * 20, f)
    seen = set()
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', t, re.S):
        try: d = json.loads(m.group(1))
        except Exception: continue
        if d.get("@type") in ("NewsArticle",):
            print(d.get("headline"), "|", (d.get("author") or {}).get("name") if isinstance(d.get("author"), dict) else d.get("author"))
            for i in d.get("image", []):
                k = (i.get("caption"), i.get("url", "").split("/")[-1])
                if k not in seen: seen.add(k); print("  IMG", (i.get("caption") or "")[:170], "|", i.get("url"), i.get("width"))
        if d.get("@type") == "VideoObject": print("  VIDEO", json.dumps({k: d.get(k) for k in ("name", "description", "duration", "contentUrl", "uploadDate", "embedUrl")})[:600])
    for k in ("published", "modified"):
        m = re.search(r'article:%s_time"[^>]+content="([^"]*)"' % k, t); print("  ", k, m.group(1) if m else "")
    i = t.find("StoryText_storyText"); seg = t[i:] if i > 0 else t
    ps = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", p))).strip() for p in re.findall(r"<p[^>]*>(.*?)</p>", seg, re.S)]
    for p in ps:
        if len(p) > 25: print("  -", p)
    print("  media:", sorted(set(re.findall(r'https?:[^"\'\\ ]+?\.(?:m3u8|mp4)[^"\'\\ ]*', t)))[:6])
