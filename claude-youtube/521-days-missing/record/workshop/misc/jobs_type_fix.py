import json, sys, urllib.parse as up
B='out/gfx/type/bg/'
ROOM=B+'ground_room.jpg'; DARK=B+'ground_dark.jpg'; DAY=B+'ground_day.jpg'; DAWN=B+'dawn_standin.jpg'; DUSK=B+'dusk_cold.jpg'
CANYON=B+'canyon_road.jpg'; HOUSE=B+'house_wide_night.jpg'; ROADFAR=B+'road_far_night.jpg'
def h(d): return '&'.join(f"{k}={up.quote(str(v))}" for k,v in d.items())
J=[]
def j(name, mode, ts, p, bg=None):
    for t in ts:
        J.append(dict(out=f"out/gfx/type/stills/{name}_{str(t).replace('.','p')}.jpg", mode=mode, t=t, hash=h(p), bg=bg))
# supers
j('super_0101_date','super',[0.35,1.4],{'a':'NOVEMBER 1, 2026','pos':'tl'},ROOM)
j('super_0201_chapter','super',[0.45,1.6],{'a':'THE DAY SHE DISAPPEARED','pos':'tl'},DUSK)
j('super_0202_date_place','super',[0.6,2.4],{'a':'MAY 29, 2025','b':'[home town], UTAH','bat':1.5,'pos':'tl'},DUSK)
j('super_0224_place','super',[0.4,1.6,3.25],{'a':'LOGAN CANYON, UTAH','pos':'tl','out':3.0},CANYON)
j('super_0301_chapter','super',[0.5,1.6],{'a':'A HOUSE IN OREGON','b':'HUNTINGTON, OREGON / 2025','pos':'tr','align':'l'},HOUSE)
j('super_0401_chapter','super',[1.6],{'a':'THE SEARCH DID NOT STOP','b':'[home county], UTAH / AUGUST 2025','pos':'tl'},ROOM)
j('super_0501_chapter','super',[1.6],{'a':'THE PHONE WITH NO CELL SERVICE','b':'HUNTINGTON, OREGON / 2026','pos':'tl','shade':0.6},DAY)
j('super_0501_fallback','super',[1.6],{'a':'THE PHONE WITH NO CELL SERVICE','b':'HUNTINGTON, OREGON / 2026','pos':'tl','shade':0.6},ROADFAR)
j('super_0601_chapter','super',[1.6],{'a':'THE STRANGER','b':'OCTOBER 2026','pos':'tl'},DARK)
j('super_0701_title','super',[0.4,1.6],{'a':'THE PERSON WHO LISTENED','pos':'tl'},ROOM)
j('super_0801_chapter','super',[1.6],{'a':'NOVEMBER FIRST','b':'NOVEMBER 1, 2026','pos':'tl'},ROOM)
j('super_0901_chapter','super',[1.6],{'a':'THE RESCUE','b':'HUNTINGTON, OREGON / NOVEMBER 1, 2026','pos':'tr','align':'l','shade':0.5},DAY)
j('super_0906_place','super',[1.6],{'a':'ONTARIO, OREGON','pos':'tl','shade':0.4},DAY)
j('super_1004_place','super',[1.6],{'a':'BOISE, IDAHO','pos':'tl'},DUSK)
j('super_1101_chapter','super',[1.6],{'a':'WHAT THE GAME DID \u2014 AND DID NOT \u2014 DO','pos':'tl'},DARK)
j('super_1201_chapter','super',[1.6,2.45],{'a':'DAY 521','b':'[home town], UTAH','pos':'tl','out':2.2},DARK)
# legal steps
j('legal_1001','legal',[0.45,1.6],{'a':'NOV 2 \u2014 COMPLAINT FILED','pos':'bl'},ROOM)
j('super_1001_chapter','super',[1.6],{'a':'WHAT THE COURT RECORD SAYS','pos':'tl'},ROOM)
j('legal_1005','legal',[0.6,1.0,1.6],{'a':'NOV 4 \u2014 FIRST APPEARANCE','prev':'NOV 2 \u2014 COMPLAINT FILED','pos':'bl'},ROOM)
# story type
for t in (0.55,0.85,1.9,2.6,3.45):
    j('story_0129_title','story_type',[t],{'w':'521 DAYS MISSING','land':0.75,'out':3.25,'y':0.56},B+f'map_slide_{t}.jpg')
j('story_1013_date','story_type',[0.7,2.4],{'w':'NOVEMBER 7, 2026'},ROOM)
j('story_1212_found_safe','story_type',[1.0,3.0,6.0],{'w':'FOUND SAFE','y':0.3},DAWN)
# counter
C28={'to':521,'enter':'rise','t0':0.25,'down':2.4,'ugo':2.75,'empty':3.7,'pos':'cl','x':0.52,'y':0.432}
j('counter_0105','counter',[0.45,1.6],{'to':521,'x':0.56,'y':0.2},ROOM)
for t in (0.6,1.8,2.6,3.2): j('counter_0128','counter',[t],C28,B+f'map_oregon_close_{t}.jpg')
for st in (0.15,0.3): j('counter_0129','counter',[round(3.36+st,2)],dict(C28,clk=3.36),B+f'map_slide_{st}.jpg')
j('counter_0315_spin','counter',[0.25,1.2],{'to':7,'enter':'spin'},DARK)
j('counter_0316_7','counter',[0.2,0.6],{'to':7,'land':0.36,'run':0.3,'uin':'on'},DARK)
j('counter_0317_30','counter',[0.3,0.6],{'to':30,'land':0.36,'run':0.3,'uin':'on'},DARK)
j('counter_0318_365','counter',[0.25,0.6],{'to':365,'land':0.36,'run':0.3,'uin':'on'},DUSK)
j('counter_0714_climb','counter',[1.85,2.05,2.6],{'to':521,'enter':'roll','land':2.2,'run':0.55},ROOM)
j('counter_0912_stop','counter',[0.75,1.05,1.6],{'to':521,'enter':'roll','land':1.2,'run':0.55},DARK)
j('counter_0913_lift','counter',[0.5,1.35,1.7,2.7],{'to':521,'enter':'on','lift':1.1},DARK)
j('counter_1201_alone','counter',[0.4,1.5],{'to':521,'unit':'','t0':0.1},DARK)
json.dump(J,open("$WORK/jobs_type_fix.json","w"))
print(len(J))
