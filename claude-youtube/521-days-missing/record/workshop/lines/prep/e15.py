import sys; sys.path.insert(0,'$WORK/lines/prep'); from ed import edit
edit('shaders/lines_rooms.glsl',[
 ("F=.045+.80*pow(1.-nd,5.);","F=.045+.80*pow(max(0.,1.-nd),5.);"),
 ("float F=.040+.96*pow(1.-abs(d.z),5.);","float F=.040+.96*pow(max(0.,1.-abs(d.z)),5.);"),
])
