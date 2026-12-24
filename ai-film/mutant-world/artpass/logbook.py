from pathlib import Path
from review import tc, scenes
import csv,itertools
src=Path('work/master.csv')
lines=[list(map(int,r)) for r in csv.reader(src.open())]
assert len(lines)==3226 and all(t[0]==n and t[2]>0 and t[5]>0 for n,t in enumerate(lines))
notes=[
(0,79,"Opening track",""),
(80,143,"Field grass",""),
(144,245,"Lucy’s hand","Right ring finger is partly hidden by the wraps."),
(246,313,"Gaku steps in",""),
(314,325,"Foreshortened fist","Full-screen streaks are intentional."),
(326,341,"Fist smear and recoil",""),
(342,377,"Knee and impact",""),
(378,419,"Ground slide","Soft detail remains as Lucy rolls through the grass."),
(420,449,"Lucy rises",""),
(450,455,"Blade, hand and wrist redraw","Wraps and fingertips still overlap at the grip."),
(456,481,"Blade follow-through",""),
(482,548,"Grip",""),
(549,569,"Lift and grit","Shoe heels cross as Lucy leaves the ground."),
(570,723,"Neck lift",""),
(724,740,"Throw",""),
(741,777,"Mud displacement",""),
(778,803,"After the throw",""),
(804,1128,"Field hold and moving grass",""),
(1129,1154,"Awakening",""),
(1155,1157,"Monochrome awakening flash",""),
(1158,1213,"Two-stage dirt eruption",""),
(1214,1311,"Field and first hook",""),
(1312,1355,"Oil strands and droplets",""),
(1356,1440,"Lucy rises",""),
(1441,1579,"Four oil legs",""),
(1580,1647,"Suspended stance",""),
(1648,1657,"Oil arc","Legs and liquid strokes briefly overlap."),
(1658,1694,"Pier strike",""),
(1695,1731,"Concrete chips and returning oil",""),
(1732,1803,"Gaku turns",""),
(1804,1906,"Black eyes",""),
(1907,1940,"Oil drop",""),
(1941,2032,"Spear assembly",""),
(2033,2161,"Spear, oil bead and foreground grass",""),
(2162,2174,"Standoff cut","The source changes camera distance and sunlight across this cut."),
(2175,2222,"Palm repair and dialogue",""),
(2223,2256,"Cleaver forms",""),
(2257,2259,"Three-way separation","Copies overlap for two passing drawings."),
(2260,2317,"Copy rush and cord cleanup","Thin curves may remain near skin and oil."),
(2318,2337,"Whip and low orbit",""),
(2338,2343,"Gaku catches the oil leg","Some soft silhouettes remain behind the grip."),
(2344,2357,"First heel hook",""),
(2358,2368,"Recoil",""),
(2369,2371,"Rolling recovery","Face and oil shapes cross during the turn."),
(2372,2425,"Fence approach",""),
(2426,2439,"Fence roll",""),
(2440,2456,"Two-foot plant","White soles overlap the wire at the plant."),
(2457,2468,"Wire recoil",""),
(2469,2487,"Shoulder drive",""),
(2488,2496,"Shoulder flash and release",""),
(2497,2509,"Pier fracture and angular blocks",""),
(2510,2534,"Leading block redrawn in perspective",""),
(2535,2541,"City reveal",""),
(2542,2555,"Four legs fold toward the tram","Carriage paint and shoes soften during the approach."),
(2556,2567,"Glass splinters","Residual softness on passengers and broken glass."),
(2568,2578,"Oil hook in carriage","Cabin detail stays soft behind the sharper foreground edge."),
(2579,2606,"Exit through glass",""),
(2607,2622,"Tram pursuit",""),
(2623,2645,"Strikes against the tram","Source motion is soft around the arm and jacket."),
(2646,2651,"Six new fighting poses and reconstructed moving tram",""),
(2652,2684,"Recoil and aerial tumble","Source softness returns around the new silhouettes."),
(2685,2690,"Rail underside passes the lens",""),
(2691,2713,"Under the rail",""),
(2714,2719,"Turn below the rail","Original paint smears remain behind the turning limbs."),
(2720,2725,"Second heel hook and catch","Gaku’s face is partly hidden by the sneaker."),
(2726,2780,"Gaku reverses the throw",""),
(2781,2858,"Chest wound seals",""),
(2859,2893,"The office window",""),
(2894,2914,"Downward hammer",""),
(2915,2918,"Ribs contact the floor and ink flash",""),
(2919,2948,"Floor slabs, chips and dust","There is a stair-step shape underneath the lifted tiles."),
(2949,2962,"Down the facade",""),
(2963,2978,"Pipe and water spray",""),
(2979,3012,"Street collapse, flame and water",""),
(3013,3039,"The survivor knocks",""),
(3040,3078,"The shield",""),
(3079,3085,"Uppercut",""),
(3086,3091,"Vertical speed drawing","Part of the underlying vertical blur is visible."),
(3092,3094,"Clock tower tilt",""),
(3095,3128,"Lucy rises past the clock",""),
(3129,3137,"Apex",""),
(3138,3145,"New sky turn and four oil legs",""),
(3146,3159,"New fall over moving roof","Some background softness remains by the rail."),
(3160,3166,"Contact and buckling metal","The contour changes as the new drawings meet the existing roof pose."),
(3167,3178,"Paint chips and recovery",""),
(3179,3225,"Gaku turns away","")]
flashes={328,360,1156,1669,2488,2917,3081}
segments={}
for lo,hi,tag,risk in notes:
 for j in range(lo,hi+1):
  assert j not in segments
  segments[j]=(tag,risk)
assert len(segments)==len(lines)
exp={}
for srcframe,g in itertools.groupby(lines,key=lambda x:x[1]):
 z=list(g)
 for i,r in enumerate(z):exp[r[0]]=len(z),i+1
refs={}
total=0
for i,(a,b,*_) in enumerate(scenes,1):
 for f in range(a,b+1):
  sec=(total+f-a)/8
  refs[f]=f'{int(sec)//60:02}:{sec%60:06.3f}'
 total+=b-a+1
with open('out/Foothold_Frame_Log.csv','w',encoding='utf-8-sig',newline='') as stream:
 writer=csv.writer(stream)
 writer.writerow(['Output frame (zero based)','Time at 24 fps (mm:ss:ff)','Moment','Flag','Residual or continuity note','Source frame','Base exposure in frames','Exposure tick','Drawn overlay','Perspective or camera change','One-frame monochrome','Line pass changed pixels at 720p','Overlay pixels at 720p','Review reel (mm:ss.sss)'])
 for f,q,line,pen,lens,changed,delta in lines:
  tag,risk=segments[f]
  span,tick=exp[f]
  chk='Check' if risk and 'intentional' not in risk else 'Intentional' if risk else ''
  writer.writerow([f,tc(f),tag,chk,risk,q,span,tick,'Yes' if pen else '','Yes' if lens else '','Yes' if f in flashes else '',line,pen,refs.get(f,'')])
print('Exposures', {k:sum(1 for duration,tick in exp.values() if duration==k and tick==1) for k in (1,2,3)})
print('Flagged spans',sum(1 for a,b,t,r in notes if r and 'intentional' not in r))
print('FX frames',sum(1 for entry in lines if entry[3]))
