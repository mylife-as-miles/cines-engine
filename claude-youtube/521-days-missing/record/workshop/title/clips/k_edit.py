import json,subprocess,sys
p='tools/footage.py'; t=open(p).read()
def r(a,b):
    global t
    if b in t: return
    assert t.count(a)==1,a; t=t.replace(a,b)
r('''  "clean"             0 to 1,''','''  "fields"            true: the source is interlaced (comb lines on what moves); its half pictures are taken apart when read
  "clean"             0 to 1,''')
r('''"-frames:v", str(n),
                          "-an", "-fps_mode"''','''"-frames:v", str(n),
                          *(["-vf", "bwdif=mode=send_frame:parity=auto:deint=all"] if s.get("fields") else []), "-an", "-fps_mode"''')
import ast,os; ast.parse(t); open(p+'.new','w').write(t); os.replace(p+'.new',p)
d=json.load(open('design/edit/footage.json'))["shots"]; S=sys.argv[1]
def put(i,**k):
    s=d[i]; s.update(k); print(subprocess.run([sys.executable,S+"/put.py",i,json.dumps(s)],capture_output=True,text=True).stdout.strip())
put("v2-05-08k",crop=[[286,162,940],[300,186,880]],grade={"like":"screen_front","ev":-0.05,"out":-0.75,"pools":[{"xy":[0.42,0.52],"r":[0.36,0.55],"soft":1.2}],"sat":1.0,"out_sat":0.7})
put("v2-06-10h",grade={"like":"kitchen","ev":0.4,"out":-0.9,"pools":[{"xy":[0.45,0.42],"r":[0.36,0.55],"soft":1.3}],"shades":[{"xy":[0.12,0.0],"r":[0.24,0.22],"soft":1.2,"ev":-2.4}]})
put("v2-06-10m",fields=True,grade={"like":"webcam","sat":0.7,"fine":2.4,"grain":1.4,"hues":[{"at":210,"width":45,"sat":0.42},{"at":45,"width":38,"sat":0.65,"where":"out"},{"at":348,"width":40,"sat":0.72}],
    "shades":[{"xy":[0.86,0.3],"r":[0.22,0.5],"soft":1.4,"ev":-0.7}]})
put("v2-06-08f",turn=3,crop=[[210,50,1032],[236,74.5,988]],grade={"like":"tree","ev":-0.75,"sat":0.95,"pools":[{"xy":[0.42,0.5],"r":[0.4,0.6],"soft":1.3}],"shades":[{"xy":[0.95,0.02],"r":[0.35,0.2],"soft":1.2,"ev":-1.6}]})
