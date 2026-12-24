def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
p="gfx3/shaders/lines_panes.glsl"; s=open(p).read()
# the far canyon: soft plates of glass and loose bubbles, nothing else
i=s.index("#ifdef CARDF"); j=s.index("#endif",i)
s=s[:i]+'''#ifdef CARDF
in vec2 lp; flat in vec4 K; in float dist; in vec3 wp; out vec4 o;      // K.z over 1: a bubble; under 1: a plate of glass. Both far out of focus: no line, no outline, nothing to read
float rr(vec2 p,vec2 b,float r){ vec2 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,q.y),0.)-r; }
void main(){ bool bub=K.z>1.; float sd=fract(K.z); vec3 hue=K.w<.42?vec3(.01,.78,.80):K.w<.66?vec3(.02,.36,1.):K.w<.86?vec3(.01,.86,.50):vec3(.30,.10,1.); vec3 c; float a;
  float wv=time<hit?0.:exp(-pow((wp.y-13.-(time-hit)*30.)/7.,2.))*exp(-(time-hit)*.9);
  if(bub){ float w=(.10+.006*dist)*(.7+.6*sd), d=rr(lp,K.xy,min(K.x,K.y)); float in_=smoothstep(w,-w,d), e=length(lp/K.xy); float ph=fract(time*.21+sd*7.); float on=.34+.9*exp(-ph*4.)*smoothstep(0.,.06,ph)+1.9*wv;
    c=hue*on*(in_*(.30+.55*exp(-e*e*1.6))+.34*exp(-d*d/(w*w*1.2)))+mix(hue,vec3(1.),.35)*on*.30*in_*exp(-dot(lp-K.xy*vec2(-.25,.42),lp-K.xy*vec2(-.25,.42))/(K.y*K.y*.16)); a=in_*.35; }
  else { float w=.20+.012*dist, d=rr(lp,K.xy,.42); float in_=smoothstep(w,-w,d); float sh=sat(.5+.5*(lp.y/K.y*.8+lp.x/K.x*.5)); float bd=exp(-pow((lp.x/K.x*.8-lp.y/K.y*.5-.7+1.4*sd)/.34,2.)); c=hue*in_*(.020+.070*sh*sh+.055*bd)*(1.+3.*wv)+hue*.05*exp(-d*d/(w*w*2.))*(1.+4.*wv); a=in_*.50; }
  float fog=exp(-max(0.,dist-6.)*.040*(1.-.45*wv)); float nr=smoothstep(.8,3.,dist); o=vec4(c*fog*nr*1.15,a*fog*nr); }
'''+s[j:]
r("lp=k*(K.xy+.35);","lp=k*(K.xy+.45+.02*max(0.,dot(A.xyz-eye,fwd)));")
# her line at the tear: the near half fades into the far half, no cut edge
r("tail, y0, y1, power;","tail, power; uniform vec3 fade;")
r("c*=power*smoothstep(tail,tail+.5,sl); o=vec4(c,","c*=power*smoothstep(tail,tail+.5,sl); float ff=smoothstep(fade.x,fade.y,sl); ff=fade.z>0.?ff:1.-ff; o=vec4(c,"); r("smoothstep(.16,.62,c.r)); }","smoothstep(.16,.62,c.r))*ff; }")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
i=s.index("        # the far canyon, back to front"); j=s.index("        # the line: between the two heads")
s=s[:i]+'''        # the far canyon, back to front: a few plates of soft glass and loose, empty bubbles. Nothing in it may look like a page or a line of text
        A_ = []
        for k in range(20): y = 17 + 52 * (k / 19) ** 1.25 + rng.uniform(-1, 1); sd = -1. if k % 2 else 1.; hh = rng.uniform(1.3, 2.5) * (1 + y * .012); A_.append((sd * (3.4 + rng.gamma(2., 1.5) + .06 * (y - 15)), y, rng.uniform(-3.6, 6.2), -sd * rng.uniform(.2, .8), hh * rng.uniform(.6, .85), hh, rng.uniform(.02, .98), rng.random()))
        for k in range(44): y = 15 + 55 * (k / 43) ** 1.3 + rng.uniform(-1, 1); sd = -1. if (k * 7) % 3 == 0 else (1. if (k * 7) % 3 == 1 else rng.choice((-1., 1.))); h = rng.uniform(.20, .46) * (1 + y * .014); A_.append((sd * (1.5 + rng.gamma(2., 1.6) + .05 * (y - 15)), y, rng.uniform(-4., 6.6), 0., h * rng.uniform(1.15, 1.75), h, 2 + rng.uniform(.02, .98), rng.random()))
        A_ = np.array(sorted(A_, key=lambda q: -q[1]), "f4"); s.nc = len(A_); s.cb = s.buf(A_.reshape(-1, 2, 4), 4)
'''+s[j:]
i=s.index("        s.panes = [((-1.9, 16.4"); j=s.index("((.42, 12.75, 1.55, .16)"); s=s[:i]+"        s.panes = ["+s[j:]
r("        s._run(s.iY, last, s.b)\n","        s._run(s.iY - 8, last, s.b)\n")
r("c = s.c; fb.use(); c.disable(moderngl.DEPTH_TEST);","c = s.c; s.thr[\"fade\"] = s.sY - .36, s.sY - .02, 1.; fb.use(); c.disable(moderngl.DEPTH_TEST);")
r("c = s.c; s.put(s.thr, mir=float(mir), Hpx=float(H), focus","c = s.c; s.thr[\"fade\"] = s.sY - .36, s.sY - .02, -1.; s.put(s.thr, mir=float(mir), Hpx=float(H), focus")
open(p,"w").write(s)
