import re, sys, json, html
t = open(sys.argv[1], encoding="utf8", errors="ignore").read()
out = []
for pg in re.split(r"<page ", t)[1:]:
    n = int(re.search(r'number="(\d+)"', pg).group(1))
    for m in re.finditer(r'<a href="([^"]+)">(.*?)</a>', pg, re.S):
        out.append({"page": n, "url": html.unescape(m.group(1)), "title": html.unescape(re.sub("<[^>]+>", "", m.group(2))).strip()})
seen, uniq = set(), []
for x in out:
    if x["url"].startswith("http") and x["url"] not in seen:
        seen.add(x["url"]); uniq.append(x)
json.dump(uniq, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
print(len(out), len(uniq))
