from pathlib import Path
from math import floor
scenes=[
(315,340,'First contact','The fist stretches into one solid drawing. One monochrome frame punctuates the hit.','The forearm briefly fills the screen before the fist lands.'),
(349,373,'The knee rises','The knee leads the leg. Lucy folds at contact and the spray carries past her.','The flash now lasts one frame. The camera settles over the next half second.'),
(441,466,'A grip in close-up','The blade has a hard leading edge. New wrist and hand lines separate the fingers.','The wraps change shape as the hands overlap.'),
(732,763,'The throw','The ground bows on the way down. Mud fans out after Lucy lands.','Watch the heavier clods drop before the fine spray.'),
(1152,1199,'The field erupts','Two waves of dirt break the silhouette. The larger clods turn as they lose speed.','The original yellow pulse is now one monochrome frame.'),
(1686,1720,'First fracture','Angular pieces chip away from the concrete as Gaku strikes the pier.','The wall stays standing. Loose chips cross his shoulders.'),
(2261,2294,'Gaku multiplies','The stray loops in the sky are cleaned up. The hand and cleaver get new edges.','A few lines can still merge with the figures in the fastest poses.'),
(2329,2360,'The heel hook','The camera banks into the swing. A pale hook connects the sole to the jaw.','The figures overlap during the turn. Watch the heel snap back into shape.'),
(2422,2462,'The fence bends','The fence curves into the roll and straightens at contact. The wire snaps as Lucy breaks free.','Brief overlap remains between the shoes and wire.'),
(2484,2512,'The pier gives way','The pier hides the burst for a beat. Tumbling blocks cross the foreground as the dust rolls back.','The smaller chips and heavier blocks follow separate arcs.'),
(2513,2540,'Past the lens','A newly drawn block turns past the camera and reveals the city behind it.','Its chipped corners carry the turn through the change of background.'),
(2541,2578,'Through the glass','Four oil limbs fold in. The pane splits before shards break into the tram.','The cabin still has soft paint behind the new oil edges.'),
(2636,2661,'Six missing drawings','The tram keeps moving across the frozen section. Gaku extends, hits and pulls his fist back.','Frames 2646 through 2651 have new actors over a rebuilt moving background.'),
(2705,2735,'The second hook','The pale sole sweeps the same arc. Gaku stops the kick this time.','Some of the original soft shapes remain visible behind the turn.'),
(2906,2949,'The floor breaks','A single ink drawing marks the shock. The tile edges lift and the blocks tumble toward us.','The original floor still has a stepped outline under the flying pieces.'),
(2961,3010,'Water and fire','A broken pipe throws spray across the lens. Debris falls through the awning and the fire flares.','Follow the separate arcs of the water, the embers and the concrete.'),
(3076,3125,'Past the clock','The uppercut launches Lucy above the dial. Her oil limbs fold and trail behind her.','A new turning silhouette carries her through the empty stretch.'),
(3134,3176,'Four legs brace','Lucy turns, drops and folds into the roof. The dent follows her landing.','The repaired background softens during the drop. The original drawings resume at frame 3160.')]
def tc(f):return f'{f//1440:02}:{(f//24)%60:02}:{f%24:02}'
def astime(n):
 c=(100*n)//8
 return '0:%02d:%02d.%02d'%(c//6000,(c//100)%60,c%100)
def write():
 seq=[];ass=[r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes
WrapStyle: 2
YCbCr Matrix: TV.601

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Lato,38,&H00F8F4F1,&H00FFFFFF,&H0,&H0,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Meta,DejaVu Sans Mono,28,&H00CFC8CA,&H00FFFFFF,&H0,&H0,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
 def label(start,end,x,y,msg,size=31,stroke='F4F0EC',bold=0,style='Main',align=7,spacing=0):
  st=f'{{\\an{align}\\pos({x},{y})\\1c&H{stroke[4:]}{stroke[2:4]}{stroke[:2]}&\\fs{size}\\b{bold}\\fsp{spacing}}}'
  ass.append(f'Dialogue: 0,{astime(start)},{astime(end)},{style},,0,0,0,,{st}'+msg)
 muted='A8A6B9'; accent='FF9D72'; active='F4EEE6'
 total=sum(b-a+1 for a,b,*_ in scenes)
 label(0,total,64,42,'FOOTHOLD     /     KNOCK TWICE',28,accent,1,'Main',7,3.5)
 label(0,total,1856,43,'FRAME REVIEW     •     1/3 SPEED',26,muted,0,'Meta',9,1.7)
 label(0,total,64,193,'ORIGINAL',26,muted,1,'Main',7,3.4)
 label(0,total,984,193,'REVISED',26,accent,1,'Main',7,3.4)
 label(0,total,64,808,'EDIT',26,accent,1,'Main',7,2)
 label(0,total,64,882,'WATCH',26,muted,1,'Main',7,2)
 label(0,total,64,989,'CLIP TIME     MM : SS : FF    /    24 FPS',22,muted,0,'Meta',7,1)
 for num,(a,b,title,work,watch) in enumerate(scenes,1):
  start=len(seq);end=start+b-a+1
  label(start,end,64,81,title,74,active,1)
  label(start,end,1856,112,f'{num:02}  /  {len(scenes):02}',31,active,0,'Meta',9)
  label(start,end,241,798,work,36 if len(work)<95 else 33,active,1)
  label(start,end,241,873,watch,34 if len(watch)<100 else 32,'CBC9D6')
  for i in range(a,b+1):
   j=len(seq);seq.append(i)
   label(j,j+1,1856,977,f'{tc(i)}      F {i:04}',34,active,0,'Meta',9,1.5)
   fill=int(1792*(j+1)/total)
   ass.append('Dialogue: 1,'+astime(j)+','+astime(j+1)+',Meta,,0,0,0,,{\\an7\\pos(64,962)\\c&H729DFF&\\p1}m 0 0 l %d 0 %d 4 0 4{\\p0}'%(fill,fill))
 Path('work/panels.ass').write_text('\n'.join(ass)+'\n');Path('work/seq').write_text(' '.join(map(str,seq))+'\n')
 print(len(seq),len(seq)/8)
if __name__=='__main__':write()
