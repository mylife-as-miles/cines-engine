import sys; sys.path.insert(0,'$WORK/lines/prep'); from ed import edit
edit('shaders/lines_panes.glsl',[
 ("vec2 dir=vec2(sign(p2.x-mid(p2.z)),0.);","float mm=p2.x-mid(p2.z); vec2 dir=vec2(mm/(abs(mm)-d2+1e-4),0.);"),
])
