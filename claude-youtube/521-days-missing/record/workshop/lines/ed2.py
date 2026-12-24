p="gfx3/shaders/lines.glsl"; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,(a[:70],s.count(a)); s=s.replace(a,b)
r("uniform float thrT, gain;","uniform float thrT, gain; uniform vec2 nf;")
r("if(any(isnan(C))) discard; o=vec4(C*al,al); }","if(any(isnan(C))) discard; o=vec4(C*al,al);\n  float zz=max(.02,dist-sA.w*nv*sharp+.12*(1.-sharp)); gl_FragDepth=clamp(.5+.5*((nf.y+nf.x)/(nf.y-nf.x)-2.*nf.y*nf.x/((nf.y-nf.x)*zz)),0.,1.); }")
# metal and glass
r("vec3 m=vec3(.20,.21,.40); vec3 r=env(R,2.4)*1.5+lines(wp,R)*.9; C=m*(r*(.5+.5*F)*br+rootL*1.25)+rootL*.10;",
  "vec3 m=vec3(.30,.33,.62); vec3 r=env(R,1.6)*2.1+lines(wp,R)*.9+sheen(R); C=m*(r*(.45+.55*F)*br+rootL*(.35+1.1*abs(p.z)/pH.z))+rootL*.05;")
r("void main(){ vec3 E=eye; vec3 w=pC+pR*lp;","vec3 sheen(vec3 R){ float a=dot(R,normalize(vec3(-.55,-.62,.56))); float b=dot(R,normalize(vec3(.75,-.25,.61))); return dawn*(vec3(.42,.50,1.15)*smoothstep(.90,.955,a)*smoothstep(1.,.965,a)*1.3+vec3(.85,.22,.75)*smoothstep(.93,.99,b)*.8); }\nvoid main(){ vec3 E=eye; vec3 w=pC+pR*lp;")
r("C+=env(R,.5)*(F*1.3+.10)+lines(wp,R)*(F*1.2+.16);","C+=(env(R,.5)*1.2+sheen(R)*.8)*(F*1.3+.13)+lines(wp,R)*(F*1.2+.20);")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("s.root[i] = (*(p - n * .012), s.jr[i, 1] * .021 - .004)","s.root[i] = (*(p - n * .035), s.jr[i, 1] * .019)")
r("(*(p - n * .01), 0)","(*(p - n * .035), 0)")
# slack: a cut line pays out near the phone; the ones that let go of the phone let go of their light a moment later
r("L[new] = np.linalg.norm(np.diff(b[new], axis=1), axis=2, keepdims=True) * 1.004","L[new] = np.linalg.norm(np.diff(b[new], axis=1), axis=2, keepdims=True); far = np.cumsum(L[new], 1); L[new] *= 1 + np.where(col[new][:, None, None], .02, (.55 + .5 * s.seed[:m][new][:, None, None]) * np.exp(-(far / 2.6) ** 2))")
r("                    if not live.any(): continue\n","                    if not live.any(): continue\n                    drop = col & live & (s.tds[:m] + .30 + .25 * s.seed[:m] < t); inv[drop, -1] = 1.; held = col & ~drop\n")
r("X[col, -1] = s.end[:m][col]","X[held, -1] = s.end[:m][held]")
r("np.array([.90, .90, 0.])","np.array([.965, .965, 0.])")
r('"lines_fall2"','"lines_fall3"')
r("dawn=mixf(.62, 1.15,","nf=(cam.near, cam.far), dawn=mixf(.80, 1.15,")
r("            s.od.bind_to_storage_buffer(2); c.blend_func","            fb.depth_mask = True; s.od.bind_to_storage_buffer(2); c.blend_func")
r("c.disable(moderngl.BLEND); fb.depth_mask = True","c.disable(moderngl.BLEND)")
open(p,"w").write(s)
