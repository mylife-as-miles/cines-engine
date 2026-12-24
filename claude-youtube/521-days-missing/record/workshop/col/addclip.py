"""Enter every finished graphic (right number of frames) in the overrides: python addclip.py   (project root)"""
import json,subprocess,pathlib
p="design/edit/overrides_v2.json"; d=json.load(open(p)); sh={s["id"]:s["frames"] for s in json.load(open("design/edit/EDL_v2.json"))["shots"]}; new=[]
for i in "v2-06-05 v2-09-01 v2-09-02 v2-09-03 v2-09-04 v2-09-05".split():
    f=pathlib.Path(f"out/gfx3/{i}.mp4")
    if not f.exists() or d.get(i,{}).get("clip")==str(f): continue
    n=int(subprocess.run(["ffprobe","-v","error","-count_packets","-select_streams","v:0","-show_entries","stream=nb_read_packets","-of","csv=p=0",str(f)],capture_output=True,text=True).stdout.strip() or 0)
    if n!=sh[i]: print(i,"has",n,"frames, needs",sh[i]); continue
    d[i]={"kind":"clip","clip":str(f),"plate":None,"gfx":None,"mode":None,"move":None,"plan":None,**{k:v for k,v in d.get(i,{}).items() if k=="see"}}; new.append(i)
if new: json.dump(dict(sorted(d.items())),open(p,"w"),indent=1,ensure_ascii=False)
print("entered:",new)
