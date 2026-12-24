import json,glob,re,sys
pat=re.compile(r"footage/r[/'\"]|photos/r[/'\"]|v2-05-09r|watershed_river_dry")
base="$SESSION_RECORD"
seen=0
for f in [base+".jsonl"]+glob.glob(base+"/**/*.jsonl",recursive=True):
    for line in open(f,errors="ignore"):
        if not pat.search(line): continue
        try: d=json.loads(line)
        except Exception: continue
        c=(d.get("message") or {}).get("content")
        if not isinstance(c,list): continue
        for b in c:
            if isinstance(b,dict) and b.get("type")=="tool_use" and b.get("name") in ("Bash","Write"):
                s=b["input"].get("command") or b["input"].get("content") or ""
                if pat.search(s) and re.search(r"cv2|ffmpeg|imwrite|VideoWriter|-vf", s) and re.search(r"(footage/r|photos/r|v2-05-09r|watershed_river_dry)",s):
                    seen+=1; print("=====",seen,f.split("/")[-1][:30],b.get("name"),len(s)); print(s[:700])
    if seen>14: break
