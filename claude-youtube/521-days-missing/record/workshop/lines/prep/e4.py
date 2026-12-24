import sys; sys.path.insert(0,'$WORK/lines/prep'); from ed import edit
edit('shaders/lines_rooms.glsl',[
 ("uniform float fl, TW;","uniform float fl, TW, gls;"),
 ("win=win*(1.-F)+(air(Rw,.4)*.8+lamps(Rw)*1.1)*F;","win=win*(1.-F*gls)+(air(Rw,.4)*.8+lamps(Rw)*1.1)*F*gls;"),
])
edit('shots_lines.py',[("fl=C.flash(tt), lnP=","fl=C.flash(tt), gls=ss(.06, .45, tt), lnP=")])
