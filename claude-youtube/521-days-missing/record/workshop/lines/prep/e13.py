import sys; sys.path.insert(0,'$WORK/lines/prep'); from ed import edit
edit('shaders/lines_rooms.glsl',[
 ("  if(!on){ vec3 wh=ow+dw*t-vC[i]","  if(!on&&i==2){ vec3 wh=ow+dw*t-vC[i]"),
 ("soft light on a wall, the dark under a table","soft light on a wall, the dark under a table (only the third room is seen from so far aside)"),
 ("st9=abs(dot(dv,vec2(-dr.y,dr.x)))*.75","st9=abs(dot(dv,vec2(-dr.y,dr.x)))*1.1"),
])
