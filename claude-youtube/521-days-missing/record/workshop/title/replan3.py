"""replan3.py: the V2 film with a title, the girl from behind, his photographs held, more real voices and clips (23 Dec 2026). Reads the
backups of the delivered version and writes timing, takes' list, shot plan, overrides, music placements, cues and foley anew: can be run again."""
import json, wave, os, copy
S="$WORK"; B=S+"/title/backup/"; Q="audio/vo/scratch/v2/"
J=lambda f: json.load(open(f,encoding="utf-8"))
def W(d,f):
    t=f+".new"; open(t,"w",encoding="utf-8").write(json.dumps(d,indent=1,ensure_ascii=False)+"\n"); os.replace(t,f)
dur=lambda n: round(wave.open(Q+n).getnframes()/24000,6)
T=J(B+"timing_v2.json"); L=J(B+"lines.json"); P=J(B+"shotplan_v2.json"); O=J(B+"overrides_v2.json")
lid=lambda x: x.get("id") or f"{int(str(x['chapter'])[:2]):02d}.{int(x['index']):02d}"
# ------------------------------------------------------------------------------------------------ lines and pauses
REAL={"01.01r":("And then she told me how she was on the news.",.5,"the other player","KUTV, 70.72 s (webcam)"),
 "06.05vr":("She only knew the county that she was in and the city that she was in. So I started sending her photos of the pictures of the homes off of Zillow so that I could be sure that she knew where she was at for sure. And once she saw the second house that I sent her, she said yes, that's it. That's where I'm at.",.5,"the other player's mother","KSL, 29.90 and 49.53 s"),
 "08.03r":("It was the most amazing feeling to know that she was okay and that she had a second chance at life.",.5,"the other player's mother","KUTV, 190.29 s (webcam)"),
 "09.03r":("I just saw a little girl reaching out a hand asking for help and I couldn't turn my back on that.",.5,"the other player's mother","KUTV, 101.04 s (webcam)")}
SPLIT={"03.01":[("03.01","She told investigators she'd met a man online that May. His name was Adam Hunter Harmel.","03_01a.wav",2.72),
                ("03.01t","He lived in Huntington, a small town in eastern Oregon.","03_01t.wav",.45)],
       "06.05t":[("06.05t","She spoke with the teenager and contacted the FBI.","06_05t1.wav",.5),
                 ("06.05w","On November first, agents received a tip about where the girl might be.","06_05w.wav",1.2)]}
PAUSE={"08.03":3.4,"09.03":.4,"09.04":6.5}
AFTER={"01.01":"01.01r","06.05t":"06.05vr","08.03":"08.03r","09.03":"09.03r"}
Lb={lid(x):x for x in L}; nT=[]; nL=[]
def add(i,text,f,pause,base,real=None):
    d=dur(f); n=len(text.split())
    nT.append({"id":i,"t0":base.get("t0",0),"dur":d,"pause_after":pause,"words":n,"text":text,**({"real":True} if real else {})})
    b=Lb.get(base["id"],{}); e={"chapter":b.get("chapter",i[:2]),"index":b.get("index",int(i[3:5])),"id":i}
    if real: e.update({"real":True,"text":text,"file":f,"duration":d,"pause_after":pause,"words":n,"voice":"real: "+real[0],"source":real[1]})
    else: e.update({"text":text,"file":f,"duration":d,"pause_after":pause,"words":n,**{k:b[k] for k in("speed","voice") if k in b}})
    nL.append(e)
for t in T:
    i=t["id"]
    for i2,tx,f,pa in SPLIT.get(i,[None]) if i in SPLIT else [(i,None,None,None)]:
        if tx: add(i2,tx,f,pa,t)
        else:
            t=dict(t); e=dict(Lb[i])
            if i in PAUSE: t["pause_after"]=e["pause_after"]=PAUSE[i]
            nT.append(t); nL.append(e)
        if i2 in AFTER:
            r=AFTER[i2]; tx2,pa2,who,src=REAL[r]; add(r,tx2,r.replace(".","_")+".wav",pa2,t,(who,src))
words=lambda X:" ".join(x["text"] for x in X if not x.get("real"))
assert words(nT)==words(T), "the narrator's words changed"
W(nT,"audio/vo/timing_v2.json"); W(nL,Q+"lines.json"); D={x["id"]:x for x in nT}
# ------------------------------------------------------------------------------------------------ the title stands on two whole bars of the music
start=1.0; at={}
for x in nT:
    at[x["id"]]=start; start+=x["dur"]+x["pause_after"]+(0 if x["id"]=="01.04" else P["holds"].get(x["id"],0))
BAR=3.383; e14=at["01.04"]+D["01.04"]["dur"]; s=e14+D["01.04"]["pause_after"]; h=6.8
for _ in range(60):
    E=at["08.03"]+h+.15; N=round(E/BAR); bar=E/N; m=round((e14+2.45)/bar); h=(m+2)*bar-s
P["holds"]["01.04"]=round(h,4); TITLE=m*bar-at["01.04"]; print(f"title at {m*bar:.3f} s = bar {m}, {2*bar*24:.1f} frames, bar {bar:.4f} s, light out at frame {bar*24:.1f}")
# ------------------------------------------------------------------------------------------------ shots
shots=P["shots"]; idx=lambda i: next(k for k,x in enumerate(shots) if x["id"]==i)
fr=lambda line,sec: round(sec/D[line]["dur"],6)
def move(i,line,sec): x=shots[idx(i)]; x["line"]=line; x["from"]=fr(line,sec)
def new(i,after,line,sec,see,note=None,clip=None,plate=None,hero=False,**ov):
    e={"id":i,"line":line,"from":fr(line,sec),"to":None,"kind":"3d" if plate else "gfx","stage":None,"cam":None,"dial":{},"gfx":None,"over":None,"see":see,"move":"push 3%","words":None,"hero":hero,"note":note}
    if plate: e["stage"],e["cam"]=plate.split("/"); P["plates"][i]=plate.replace("/","/final_")
    if clip: ov={"kind":"clip","clip":clip,"plate":None,"gfx":None,"mode":None,"move":None,"plan":None,**ov}
    if ov: O[i]=ov
    shots.insert(idx(after)+1,e)
def drop(i): shots.pop(idx(i)); O.pop(i,None); P["plates"].pop(i,None)
def toclip(i,clip,see,note,**k): x=shots[idx(i)]; x["see"]=see; x["note"]=note; O[i]={"kind":"clip","clip":clip,"plate":None,"gfx":None,"mode":None,"move":None,"plan":None,**k}
def toplate(i,plate,see,note=None,**k): x=shots[idx(i)]; x["kind"]="3d"; x["stage"],x["cam"]=plate.split("/"); x["see"]=see; x["note"]=note; x["dial"]={}; P["plates"][i]=plate.replace("/","/final_"); O.pop(i,None); (O.update({i:k}) if k else None)
F="out/footage/"
new("v2-01-02c","v2-01-02b","01.01r",0,"Real footage: the player carries his open laptop, the real game on it; his own voice over it.","KOAA, Nov 2026; his voice from KUTV. He is 16: heard, never shown or named.",clip=F+"v2-01-02c.mp4")
new("v2-01-11","v2-01-10","01.04",TITLE,"The title. A valley at nightfall from the air: the lights of a town come on, and one orange light goes out: 521 DAYS MISSING.","Two whole bars of the music; the light goes out on the second.",clip="out/title/valley.mp4",hero=True,add_layers=[{"page":"type","mode":"title","t0":0.0,"hold":True,"params":{"w":"521 DAYS MISSING","size":152,"land":1.35,"last":3.39,"y":0.215,"matte":0,"drift":0.02}}])
# her own room
new("v2-02-01b","v2-02-01","02.01",2.93,"She sits on her bed in her own room, her back to us, the phone lit in her hands.","Our own figure. Never her face, her name or a photograph of her.",plate="girl_room/goodnight",hero=True)
drop("v2-02-02")
toplate("v2-02-03","girl_room/doorway_night","The same evening from her door: she is on the bed, her back to us; the phone goes dark.","The next morning's picture (v2-02-07) is this frame without her.",hero=True)
# his photographs, the sign, the map
toclip("v2-03-02","out/photos/v2-03-02.mp4","The lamp comes on over one photograph of him, then the second: two photographs of one man, held in silence after his name.","The author supplied the photographs (22 Dec 2026). The faces are never changed, marked or lit for effect; the files stay outside Git."); move("v2-03-02","03.01",3.74)
move("v2-03-02b","03.01t",-.02); move("v2-03-03","03.01t",2.22); O["v2-03-03"]["in"]=2.2
# the real game
toclip("v2-05-08",F+"v2-05-08k.mp4","Real footage: the real game on a phone in two hands.","KSL report, Nov 2026 (shown by KKTV).",**{"in":0.375})
toclip("v2-05-09","out/screens/v2-05-09g.mp4","The real game's vote on the player's own screen in his dark room.","The game's picture is from KOAA's report, Nov 2026; the room is ours.")
# she sent the stories
new("v2-06-06s","v2-06-05","06.04",-.25,"Over her shoulder in the cellar: her hands, the phone, the pale light of the page.","Our own figure, from behind.",plate="basement_room/share",hero=True)
move("v2-06-06","06.04",2.0); O["v2-06-06"]["in"]=2.0
# his mother: the picture stops on her last word; the FBI; how they found the house
O["v2-06-07c"]["clip"]=F+"v2-06-07c_hold.mp4"
move("v2-06-08","06.05r",8.92)
new("v2-06-08f","v2-06-08","06.05t",2.02,"Real footage: the sign of an FBI office.","KSL report, Nov 2026.",clip=F+"v2-06-08f.mp4")
new("v2-06-08g","v2-06-08f","06.05vr",-.02,"The cellar from the back of the room: she sits on the floor against the bed, small, the phone in her hands.","Our own figure, from behind.",plate="basement_room/call_wide",z=1.3,c=[.5,.56])
new("v2-06-10h","v2-06-08g","06.05vr",3.8,"A laptop on a table at night: the photograph of a house appears, the first one she sends.","Our own houses, no site, no window, no names (tools/house_photos.py).",clip="out/screens/v2-06-10h.mp4",hero=True)
new("v2-06-10n","v2-06-10h","06.05vr",9.375,"Close on the page: the first house goes, the second comes and is the right one.","It is the house of v2-08-03, seen here for the first time by day.",clip="out/screens/v2-06-10n.mp4",hero=True)
new("v2-06-10s","v2-06-10n","06.05vr",14.2,"The girl from behind, the phone's orange light on her.","'That's where I'm at.'",plate="basement_room/call_lit",z=1.3,c=[.5,.56])
drop("v2-06-10")
x=shots.pop(idx("v2-06-09")); shots.insert(idx("v2-06-10s")+1,x); move("v2-06-09","06.05w",-.3); O["v2-06-09"]["reveal"]["at"]="06.05w+0.55"
move("v2-06-11","06.05w",2.45)
O["v2-06-11"]["in"]=0.0
# in place of pictures seen before
toplate("v2-05-05","basement_room/call_wide","The whole cellar by day: she sits far away in it, small, her back to us.","'who she could reach'",z=1.04,c=[.5,.52],move={"push":6})
toplate("v2-07-02","basement_room/share","Over her shoulder in the dark: the phone comes on in her hands, orange.","'who was sending them': the answer is seen before it is known.",file="out/stages/basement_room/color_share_off.png",z=1.06,c=[.54,.5],move={"push":5},reveal={"file":"out/stages/basement_room/color_share_signal.png","wipe":False,"at":"07.02+0.35","dur":0.35})
toplate("v2-07-08","house_exterior/road_far_amber0","The house far down its road at nightfall.","'She told them about the house'",move={"push":7},c=[.5,.52])
toplate("v2-02-11d","girl_room/goodnight","The girl on her bed that evening, from behind, the phone dark.","Under her mother's own words.",file="out/stages/girl_room/color_goodnight_off.png",z=1.34,c=[.62,.47],move={"push":5})
O["v2-03-09"]={**O.get("v2-03-09",{}),"z":1.16,"c":[.51,.56],"move":{"push":8}}
O["v2-05-13"]["play"]=[q for q in O["v2-05-13"]["play"] if not any(w in q["file"] for w in("violet","s_red"))]
O["v2-04-08"]["in"]=0.17
for i in("v2-01-02c","v2-06-06b","v2-05-08"): O[i]["clip"]="out/footage/r/"+i+".mp4"; O[i].pop("in",None)
O["v2-05-09"]["clip"]="out/screens/v2-05-09r.mp4"; O["v2-07-07"]["clip"]="out/stages/desert_road/night_away_slow.mp4"
# the call
toclip("v2-07-03",F+"v2-07-03s.mp4","Three pictures side by side: his mother at her laptop (real), the girl from behind, the agents who listen.","No call window, no interface.",hero=True); drop("v2-07-04"); drop("v2-07-05")
new("v2-07-05p","v2-07-03","07.04",-.02,"One of his photographs among the papers on the agents' desk, late.","As before: the face is not changed.",clip="out/photos/r/v2-07-05p.mp4")
# found
new("v2-08-04m","v2-08-04","08.03r",.125,"Real footage: the other player's mother on what it meant.","KUTV, Nov 2026, in sync.",clip=F+"v2-08-04m.mp4")
move("v2-08-05","08.04",-.5)
new("v2-08-06p","v2-08-06b","08.05",0,"His photograph under a paper clip in an open folder.","As before.",clip="out/photos/r/v2-08-06p.mp4")
move("v2-08-07","08.05",2.4); move("v2-08-08","08.05",4.55)
new("v2-08-09d","v2-08-08","08.06",0,"Real footage: the court paper with the two names of the case.","KSL report, Nov 2026. No mark on his name.",clip=F+"r/v2-08-09d.mp4")
move("v2-08-09","08.06",2.55)
# the end
new("v2-09-04r","v2-09-04","09.03r",-.05,"Her hands and the phone again, from behind.","'... a little girl reaching out a hand asking for help'",plate="basement_room/share",file="out/stages/basement_room/color_share_signal.png")
new("v2-09-04m","v2-09-04r","09.03r",2.417,"Real footage: the other player's mother, silent.","KUTV, Nov 2026: a listening moment of the same interview.",clip=F+"v2-09-03b.mp4")
new("v2-09-05w","v2-09-05","09.04",3.339,"Morning. She stands at a window with her back to us.","No reunion, no place, no words.",plate="safe_room/window",hero=True)
move("v2-09-06","09.04",6.839)
for k,x in enumerate(shots):                                                # 'to' is for reading: where the next picture begins
    n=shots[k+1] if k+1<len(shots) else None
    if n and n["line"]==x["line"]: x["to"]=n["from"]
    elif n: x["to"]=round(1+(D[x["line"]]["pause_after"]+P["holds"].get(x["line"],0))/D[x["line"]]["dur"],4)
W(P,"design/shotplan_v2.json"); W(O,"design/edit/overrides_v2.json")
# ------------------------------------------------------------------------------------------------ music, room sound, small sounds
M=J(B+"placements_v2.json"); one,two=M["cues"]
one["to"]="08.03r+4.4"; a=one["auto"]
k=next(i for i,q in enumerate(a) if q[0]=="02.01"); a[k:k+1]=[["01.04",5],["01.04$+2",6],["02.01-6",8.5],["02.01-0.7",8.5],["02.01+0.5",3]]
for q in a:
    q[0]={"?06.05v":"06.05vr","?06.05v+7.5":"06.05vr+16","?06.05w+3":"06.05w+3","06.05t+4":"06.05t+2.5"}.get(q[0],q[0])
two["at"]="08.03r-0.04"; two["auto"]=[["08.03r",0.5],["08.03r+3",1.5],["08.03r+6.4",1.5]]+two["auto"]
two["auto"]=[q for q in two["auto"]]; j=next(i for i,q in enumerate(two["auto"]) if q[0]=="09.04"); two["auto"].insert(j,["09.03r",-1.5]); two["auto"].insert(j+1,["09.03r+4.8",-1.0])
M["about"]=M["about"].replace("begins under 08.04","begins under 08.03r"); W(M,"audio/score/placements_v2.json")
C=J(B+"cues_v2.json"); b={x["id"]:x for x in C["beds"]}
def bed(i,f,t,s,l,why,x=.5,**k): return {"id":i,"from":f,"to":t,"sound":s,"lufs":l,**k,"xfade":x,"why":why}
def put(after,*new_):
    k=next(i for i,q in enumerate(C["beds"]) if q["id"]==after); C["beds"][k+1:k+1]=list(new_)
b["B01b"]["to"]="v2-01-11"; put("B01b",bed("B01t","v2-01-11","02.01","amb_lake_dusk",-44,"the title: evening air over the valley",.6))
b["B13d"]["to"]="v2-08-04m"; put("B13d",bed("B13m","v2-08-04m","v2-08-05","amb_house_night",-50,"the other player's mother: her recording brings its room, so almost nothing"),
 bed("B13e","v2-08-05","v2-08-06","amb_desert_wind",-42,"the drive away",.6))
b["B13l"]["to"]="v2-08-06p"; put("B13l",bed("B13p","v2-08-06p","v2-08-07","amb_office_night",-46,"the folder on the desk"))
b["B15"]["to"]="v2-09-05w"; put("B15",bed("B16","v2-09-05w","v2-09-06","amb_dawn_birds",-45,"morning outside her window; it stops with the picture",.25))
b["B09k"]["why"]="the other player's mother, her own rooms by day, and what she tells: her recordings bring their rooms, so almost nothing"
W(C,"audio/cues_v2.json")
Y=J(B+"foley_v2.json"); Y["shots"].pop("v2-05-09",None); Y["shots"]["v2-03-02"]=[[0.12,"relay",{"db":-27,"x":0.1,"size":1.3,"soft":0.8}]]; W(Y,"audio/foley_v2.json")
