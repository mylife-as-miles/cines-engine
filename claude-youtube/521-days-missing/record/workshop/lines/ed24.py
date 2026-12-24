p="gfx3/shaders/lines_panes.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
# darker air, light only far down the canyon
r("mix(vec3(.0004,.0055,.0095),vec3(.0004,.011,.024),","mix(vec3(.0002,.0022,.0045),vec3(.0002,.0050,.0125),")
r("pow(sat(f),42.)*.9+vec3(.002,.105,.150)*pow(sat(f),7.)*.55;","pow(sat(f),60.)*.42+vec3(.001,.070,.115)*pow(sat(f),9.)*.40;")
r("o=vec4(air(d),1.); }","o=vec4(air(d),apert/focus*Hpx*.9); }")
r("float w=max(px*.8,apert*abs(1./focus-1./dist)*dist*2./lens*.55);","float w=px*.8;")
r("vec3 c=hue*(.022+.055*sat(.5+lp.y/K.y*.5))*in_+","vec3 c=hue*(.012+.050*sat(.5+lp.y/K.y*.5))*in_+")
r("*ed*1.25+hue*.10*","*ed*.75+hue*.07*"); r("bh*on*(.55+.45*","bh*on*1.5*(.40+.60*"); r("float a=in_*.42*fog;","float a=in_*.55*fog;")
# the panes: clear and dark, bright only where light collects
r("vec3 tr=exp(-ab*l*(kindB>.5?2.2:2.0));","vec3 tr=exp(-ab*l*(kindB>.5?2.2:4.5))*(kindB>.5?1.:.86);")
r("C+=col*(.010+.030*sat(p.z/sH.z*.5+.5))+col*rimI*(.34+.9*pow(1.-nv,2.))*sE.w; float li=abs(ed-.055); C+=mix(col,vec3(1.),.3)*exp(-li*li*60000.)*.16*sE.w; }",
  "C+=col*.006+col*(rimI*(.10+.25*sat(p.z/sH.z*.5+.5))+pow(rimI,4.)*(.5+1.6*pow(1.-nv,2.)))*sE.w; vec3 bl=vec3(0.); for(int i=0;i<nB;i++){ vec3 m=bP[i].xyz-wp; bl+=bL[i].rgb*bL[i].a/(dot(m,m)*16.+.55); } C+=min(bl,vec3(3.))*(.045+.35*rimI); }     // its bubbles shine on it")
r("uniform float kindB, pop;","uniform float kindB; uniform int nB; uniform vec4 bP[6], bL[6];")
r("float cm=sE.w*(1.25*exp(-dc*dc*2.2)+.35);","float cm=sE.w*(1.15*exp(-dc*dc*3.4)+.16+.30*sat(-p.z/sH.z*.7+.1));")
r("e*=1.7*(1.-exp(-mx/1.7))/mx; C=C*(1.-.75*sat(cm))+e+","float el=mix(1.05,1.6,sat(col.g)); e*=el*(1.-exp(-mx/el))/mx; C=C*(1.-.60*sat(cm))+e+")
r("*(.20+.7*sE.w); }","*(.35+.9*sE.w); }")
r("glint(wp+N*.01,R,.012)*2.4;","glint(wp+N*.01,R,.012)*1.6;"); r("w=w0+.035*t","w=w0+.012*t")
r("rf=air(R)*1.6+lampsB(R,.02)*.9","rf=air(R)*1.6+lampsB(R,.02)*1.25")
r("C=mix(textureLod(backT,u0,0.).rgb,C,nr); o=vec4(C,1.); }","C=mix(textureLod(backT,u0,0.).rgb,C,nr); o=vec4(C,apert*(1./focus-1./z)*Hpx); }")
# her line: deep, with the brightness only in what travels
r("float I=1.15+pk*1.5+tip*3.5;","float I=.72+pk*1.5+tip*3.2;"); r("(pk*.9+tip*2.5+.15); c*=power*smoothstep(tail,tail+.5,sl); o=vec4(c,0.); }","(pk*.9+tip*2.5+.04); c*=power*smoothstep(tail,tail+.5,sl); o=vec4(c,sat(c.r*1.6)); }")
# the tear: longer shards, thicker walls
r("k*(.75*n1+.22*f1)-q.x,q.x-c-pr-k*(.75*n2+.22*f2)","k*(.95*n1+.09*f1)-q.x,q.x-c-pr-k*(.95*n2+.09*f2)")
r("float th=.05+.26*smoothstep(0.,.6,sW);","float th=.05+.50*smoothstep(0.,.6,sW);")
r("exp(-d1/(.010+w))*2.6+exp(-d1/.075)*.85+exp(-d1/.42)*.16","exp(-d1/(.010+w))*2.0+exp(-d1/.060)*.70+exp(-d1/.42)*.15")
r("(.35+1.1*st*s2+.6*exp(-k*9.))*heat","(.10+1.5*st*st*s2+.9*exp(-k*14.))*heat")
r("o=vec4(textureLod(src,uv,0.).rgb*gainC,0.); }","vec4 c=textureLod(src,uv,0.); o=vec4(c.rgb*gainC,c.a); }")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; s.V[s.card]","c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ZERO, moderngl.ONE; s.V[s.card]")
r("c.blend_func = moderngl.ONE, moderngl.ONE; s.V[s.thr].render(moderngl.TRIANGLES, (j - i) * 6","c.blend_func = moderngl.ONE, moderngl.ONE, moderngl.ZERO, moderngl.ONE_MINUS_SRC_ALPHA; s.V[s.thr].render(moderngl.TRIANGLES, (j - i) * 6")
# bubbles first worked out, then the pane they light, then the bubbles drawn
i=s.index("            i = max(s.iY, int(np.searchsorted(s.P[s.iY:, 1], y)) + s.iY); last = s._run(i, last, s.b); s._pane("); j=s.index("            q = []\n")
s=s[:i]+s[j:]
r("h1 = abs(math.sin(u * 91.7","h1 = abs(math.sin(u * 91.7") 
r("+ n * (.15 + .03 * h1) + (0, 0, w); q.append(((*p, a), (hw * k, .062 * k, .150 * k, .148 * k), (*col, lit), 1.))","+ n * (.26 + .10 * h1) + (0, 0, w); q.append(((*p, a), (hw * k, .105 * k, .155 * k, .150 * k), (*col, lit), 1.))")
r("            yb = y - .16; i =","            i = max(s.iY, int(np.searchsorted(s.P[s.iY:, 1], y)) + s.iY); last = s._run(i, last, s.b); bp = np.zeros((6, 4)); bl = np.zeros((6, 4)); m = len(q); bp[:m] = [b[0] for b in q]; bl[:m] = [b[2] for b in q]; s.put(s.slab, nB=m, bP=bp, bL=bl); s._pane((x, y, z, a), hs, (*s.TEALG, 1.0), 0.)\n            yb = y - .28; i =")
r("(.80, 12.28, 1.83)], 260)","(.86, 12.10, 1.86), (.72, 12.42, 1.80)], 260)")
r("((-3.3, 15.0, 2.5, .38), (.85, .05, 1.45, .17)","((-1.9, 16.4, 2.1, .30), (.85, .07, 1.45, .17)"); r("((4.0, 15.4, .9, -.42), (.85, .05, 1.40, .17)","((4.6, 15.8, .9, -.42), (.85, .07, 1.40, .17)")
r("((.42, 12.75, 1.55, -.06), (.98, .055, 1.42, .19)","((.42, 12.75, 1.55, .16), (.98, .085, 1.42, .19)"); r("((2.45, 11.7, 1.95, -.60), (.60, .045,","((2.55, 12.0, 1.95, -.60), (.60, .070,"); r("((-1.75, 11.2, 1.20, .55), (.62, .045,","((-1.32, 10.7, 1.20, .55), (.62, .070,")
s=s.replace("(.52, .042,","(.52, .065,")
r("head = Track((0, B.s1 + .01), (.72, B.s1 + .01)","head = Track((0, B.s1 - .03), (.72, B.s1 - .03)")
i=s.index("(2.12, (-.02, 6.75, 1.62)), (2.5,"); j=s.index("    at = Track((0, (.30, 1.6, .98))")
s=s[:i]+"(2.12, (-.10, 6.75, 1.52)), (2.5, (-.52, 8.35, 1.26)), (3.2, (-.86, 8.86, 1.08)), (dur, (-1.04, 9.06, 1.02)))\n"+s[j:]
r("(2.5, (.34, 12.6, 1.55)), (dur, (.42, 12.7, 1.52))","(2.5, (.34, 12.6, 1.56)), (dur, (.44, 12.7, 1.52))")
r("ab=mixf(.006, .013, ss(2.1, 2.7, t))","ab=mixf(.012, .036, ss(2.1, 2.7, t))")
open(p,"w").write(s)
