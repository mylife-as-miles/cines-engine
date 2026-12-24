import sys; sys.path.insert(0,'$WORK/lines/prep'); from ed import edit
edit('shaders/lines_rooms.glsl',[
 ("vec3 ground(vec3 p,vec3 d,float t){ vec2 w=vec2(textureLod(noiseT,p.xy*.17+.1,2.).r-textureLod(noiseT,p.xy*.17+vec2(.112,.1),2.).r,textureLod(noiseT,p.xy*.17+.1,2.).r-textureLod(noiseT,p.xy*.17+vec2(.1,.112),2.).r); float g=textureLod(noiseT,p.xy*.9,1.).r;\n  vec3 n=normalize(vec3(w*.55+vec2(ign(gl_FragCoord.yx+7.),ign(gl_FragCoord.xy+31.))*.028,1.)), R=reflect(d,n);",
  "vec3 ground(vec3 p,vec3 d,float t){ vec2 q=p.xy*.10+.1; float n0=textureLod(noiseT,q,4.2).r; vec2 w=vec2(n0-textureLod(noiseT,q+vec2(.018,0.),4.2).r,n0-textureLod(noiseT,q+vec2(0.,.018),4.2).r); float g=smoothstep(.25,.75,textureLod(noiseT,p.xy*.31+.4,2.5).r);      // wet stone: long, calm swells, and patches where it is less wet\n  vec3 n=normalize(vec3(w*.34,1.)), R=reflect(d,n);"),
 ("r+=SIG*glint(p,R,.014,.035)*1.25;","r+=SIG*glint(p,R,.022,.060)*1.5;"),
 ("c=c*(1.-F)+(Ld*2.2+air(R,.5)*.8)*(F+.030);","c=c*(1.-F)+(Ld*1.0+air(R,.5)*.8)*(F+.020);"),
 ("uniform int NP, first; uniform float rad; out vec2 ax;","uniform int NP, first; uniform float rad; uniform vec4 inr; out vec2 ax;"),
 ("vec4 g2=cam*vec4(p-fwd*.045,1.);","vec4 g2=cam*vec4(p-fwd*(sl<inr.x||sl>inr.z?.045:.008),1.);"),
 ("so what it lies on does not cut it in half","so what it lies on does not cut it in half: in a room more than outside"),
])
edit('shots_lines.py',[
 ("cv2.GaussianBlur(ph, (0, 0), 6.)","cv2.GaussianBlur(ph, (0, 0), 3.4)"),
 ("Ch = A - hang[:, 1] * (hh - .016)","Ch = A - hang[:, 1] * (hh + .007)"),
])
