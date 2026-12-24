p="gfx3/shaders/lines_panes.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("#define NT 26","// the eye's own travel inside one moment, a different part of it for every pixel: moments melt into real motion blur\nuniform vec3 dE; uniform float mom;\nfloat ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))+mom*.61803399)-.5; }\n#define NT 26")
r("lp=g*(sH.xyz+.02);","lp=g*(sH.xyz+.02+min(.12,length(dE)*1.2));")
r("vec3 o0=(eye-sC.xyz)*M, d=normalize(lp-o0);","vec3 o0=(eye-sC.xyz)*M, d=normalize(lp-o0); o0+=(dE*ign(gl_FragCoord.xy))*M;")
r("float t=max(0.,max(mn.x,max(mn.y,mn.z)));","vec3 mx3=max(m0,m1); float t=max(0.,max(mn.x,max(mn.y,mn.z))); if(t>min(mx3.x,min(mx3.y,mx3.z))) discard;")
i=s.index("#ifdef SEAM"); a,b=s[:i],s[i:]
b=b.replace("if(d.y<.02) discard; float t=(sY-eye.y)/d.y;","if(d.y<.02) discard; vec3 eye=eye+(mir>.5?vec3(0.):dE*ign(gl_FragCoord.xy)); float t=(sY-eye.y)/d.y;",1); s=a+b
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("g, c = s.g, s.c; v = s.st(t); s.v = v; asp","g, c = s.g, s.c; v = s.st(t); s.v = v; s.sub = sub; s.n = getattr(s, \"n\", 0) + 1; asp")
r('hit=v["hit"])','hit=v["hit"], dE=v["go"] / s.sub, mom=float(s.n % 64))')
r("hit=2.38, rad=","hit=2.38, go=(ey(t + .004) - ey(t - .004)) / .008 * .5 / FPS, rad=")
open(p,"w").write(s)
