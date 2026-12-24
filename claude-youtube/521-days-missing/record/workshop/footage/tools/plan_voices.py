import json
T="audio/vo/timing_v2.json"; P="design/shotplan_v2.json"; O="design/edit/overrides_v2.json"
F=1/24
t=json.load(open("$WORK/col/timing_before_voices.json")); by={x["id"]:x for x in t}
new=[]
def real(i,fr,pf,text): return {"id":i,"t0":0,"dur":round(fr*F,6),"pause_after":round(pf*F,6),"words":len(text.split()),"text":text,"real":True}
for x in t:
    if x["id"]=="06.05":
        a=dict(x,dur=2.26,pause_after=0.25,words=6,text="The other player's mother got involved."); new.append(a)
        new.append(real("06.05r",212,14,"She told me that she was being held against her will right now with a man that was older than her and he was hurting her. And that sentence absolutely grabbed me in every way as a mother."))
        b=dict(x,id="06.05t",dur=round(10.701-2.26,3),words=22,text="She spoke with the teenager and contacted the FBI. On November first, agents received a tip about where the girl might be."); new.append(b); continue
    new.append(x)
    if x["id"]=="02.07": new.append(real("02.07r",379,15,"She knows I won't stop till I find her. I haven't given up on her yet. I raised her by myself, through the good, the bad, the ugly. I really do think she was coerced into this. Someone manipulated her into doing this."))
    if x["id"]=="08.02": new.append(real("08.02r",143,14,"I told her to face those basement stairs and run up them and down that hallway and grab that front door because that was her freedom."))
    if x["id"]=="08.04": new.append(real("08.04r",88,15,"I'm so happy that she was able to trust me and put her faith into me."))
json.dump(new,open(T,"w"),indent=1,ensure_ascii=False); open(T,"a").write("\n")
p=json.load(open("$WORK/col/plan_before_voices.json")); S=p["shots"]; ix=lambda i:[s["id"] for s in S].index(i)
def sh(i,line,a,b,kind,stage,cam,see,note): return {"id":i,"line":line,"from":round(a,6),"to":round(b,6),"kind":kind,"stage":stage,"cam":cam,"dial":{},"gfx":None,"over":None,"see":see,"move":"push 5%","words":None,"hero":False,"note":note}
d=379*F; q=lambda s:s/d
k=ix("v2-02-11")+1
S[k:k]=[sh("v2-02-11b","02.07r",0,q(2.5),"gfx",None,None,"Real footage: leaves and a trunk behind the girl's mother as she speaks, her hair at the edge, never her face.","The author's clip (23 Dec 2026). Her face and the girl's photos in it stay out."),
 sh("v2-02-11c","02.07r",q(2.5),q(6.0),"3d","girl_room","wide_dusk","The girl's room at dusk, her desk lamp still on.","Her mother's voice goes on over it."),
 sh("v2-02-11d","02.07r",q(6.0),q(9.875),"gfx",None,None,"Real footage: the tree again, light through the leaves.","As before."),
 sh("v2-02-11e","02.07r",q(9.875),q(394*F),"3d","girl_room","cable","A charging cable on the desk, nothing on its end.","'Someone manipulated her into doing this.'")]
i=ix("v2-06-07"); S[i]["to"]=round(2.51/2.26,6)
B=10.701-2.26
for n in ("v2-06-08","v2-06-09","v2-06-10","v2-06-11"):
    s=S[ix(n)]; s["line"]="06.05t"; s["from"]=round((s["from"]*10.701-2.26)/B,6); s["to"]=round((s["to"]*10.701-2.26)/B,6)
r=212*F
S[i+1:i+1]=[sh("v2-06-07b","06.05r",0,(126*F)/r,"gfx",None,None,"Real footage: the other player's mother in her kitchen, telling it. Her son is out of the frame.","NBC News report, sent by the author. She spoke on national television; her son is 16 and is not shown."),
 sh("v2-06-07c","06.05r",(126*F)/r,(226*F+0.2601)/r,"gfx",None,None,"Real footage: her face, close, as she says what that sentence did to her.","As before.")]
i=ix("v2-08-04"); d3=by["08.03"]["dur"]
S[i]["from"]=round(-(57*F)/d3,6)
S[i:i]=[sh("v2-08-03b","08.02r",0,(100*F)/(143*F),"gfx",None,None,"Real footage: the other player's mother telling how she led the girl to the front door.","NBC News report. The picture leaves her for our own front door on the words 'that front door'.")]
i=ix("v2-08-06")+1
S[i:i]=[sh("v2-08-06b","08.04r",0,103/88,"3d","lantern","two","The orange lamp and the blue one, side by side.","The other player's own voice, without his face or name.")]
p["plates"].update({"v2-02-11c":"girl_room/final_wide_dusk","v2-02-11e":"girl_room/final_cable","v2-08-06b":"lantern/final_two"})
json.dump(p,open(P,"w"),indent=1,ensure_ascii=False); open(P,"a").write("\n")
o=json.load(open(O)); clip=lambda f:{"kind":"clip","clip":f"out/footage/{f}.mp4","plate":None,"gfx":None,"mode":None,"move":None,"plan":None}
for n in ("v2-02-11b","v2-02-11d","v2-06-07b","v2-06-07c","v2-08-03b","v2-05-08"): o[n]=clip(n)
o["v2-02-11c"]={"z":1.37,"move":{"push":4.5,"drift":-1.0},"c":[0.64,0.36]}
o["v2-02-11e"]={"move":{"push":7,"drift":-1.2},"c":[0.5,0.45]}
o["v2-08-06b"]={"z":1.12,"move":{"push":5,"drift":0.8},"c":[0.47,0.42]}
json.dump(o,open(O,"w"),indent=1,ensure_ascii=False); open(O,"a").write("\n")
