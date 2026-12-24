W='$WORK/lines/work/gfx3/'
def edit(f,pairs):
    a=open(W+f).read()
    for x,y in pairs:
        assert a.count(x)==1,(f,a.count(x),x[:80]); a=a.replace(x,y)
    open(W+f,'w').write(a)
edit('shaders/lines_rooms.glsl',[
 ("(e+.12)/.72),b*4.5)","(e+.12)/.6872),b*4.5)"),
 ("for(int i=0;i<3;i++){ if(pnC[i].w<.5) continue; vec3 q=wp-pnC[i].xyz, E=eye-pnC[i].xyz;","for(int i=0;i<3;i++){ if(pnC[i].w<.5){ if(rm==i) discard; continue; } vec3 q=wp-pnC[i].xyz, E=eye-pnC[i].xyz;"),
 ("uniform float asp;      // prints:","uniform float asp; uniform vec3 lnP;      // prints:"),
 ("c+=SIG*exp(-(top-p.y)/.055)*.26*tP[NT-2].w;","c+=SIG*exp(-(top-p.y)/.055)*.26*lnP[i];"),
 ("+SIG*exp(-y*y*9.)*(.25+.75*g)*.9;","+SIG*exp(-y*y*9.)*(.25+.75*g)*.9*lnP[i];"),
 ("return mix(c,vec3(1.5,1.8,2.2),sat(heat*1.15))+vec3(.5,.7,1.)*heat*.5; }","return mix(c,vec3(1.1,1.35,1.7),heat*.62)+vec3(.35,.55,.85)*heat*.35; }"),
])
edit('shots_lines.py',[
 ("fl=C.flash(tt), TW=1920.,","fl=C.flash(tt), lnP=np.clip((h2 - k2[6:9]) / .06, 0, 1), TW=1920.,"),
 ("(3.8, (.32, 3.26, 1.41)), (s.dur + .1, (.38, 3.54, 1.40)))","(3.8, (.31, 3.24, 1.41)), (s.dur + .1, (.35, 3.45, 1.40)))"),
 ("(3.8, (.48, 7.5, 1.46)), (s.dur + .1, (.55, 7.5, 1.45)))","(3.8, (.46, 7.5, 1.46)), (s.dur + .1, (.50, 7.5, 1.45)))"),
])
