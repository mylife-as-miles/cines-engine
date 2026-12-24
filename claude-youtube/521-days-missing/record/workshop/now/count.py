import json,subprocess
from concurrent.futures import ThreadPoolExecutor
e=json.load(open("design/edit/EDL_now.json"))
f=[f"out/film/shots/{s['id']}.mp4" for s in e["shots"]]
def n(p):
    r=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-count_packets","-show_entries","stream=nb_read_packets,r_frame_rate,avg_frame_rate,duration,start_time,width,height","-of","json",p],capture_output=True,text=True)
    s=json.loads(r.stdout)["streams"][0]; return int(s["nb_read_packets"]),s["r_frame_rate"],s["avg_frame_rate"],s["duration"],s["start_time"],s["width"],s["height"]
with ThreadPoolExecutor(4) as x: r=list(x.map(n,f))
print(len(f),"files", len(e["shots"]),"shots", sum(a[0] for a in r),"packets", sum(s["frames"] for s in e["shots"]),"wanted", e["total_frames"])
for s,p,a in zip(e["shots"],f,r):
    if a[0]!=s["frames"] or a[1]!="24/1" or a[2]!="24/1" or abs(float(a[3])-s["frames"]/24)>1e-3: print(s["id"],"wanted",s["frames"],"has",a)
