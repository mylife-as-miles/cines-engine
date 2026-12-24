p="gfx3/shaders/lines.glsl"; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,(a[:70],s.count(a)); s=s.replace(a,b)
r("float W=sqrt(hw*hw+coc*coc+mb*mb+.36)+.35;","float W=sqrt(hw*hw+coc*coc+mb*mb+.30)+.55;")
r("float cov=smoothstep(0.,1.,min(1.,(1.-a)*W/1.35));","float cov=min(1.,(1.-a)*W)*min(1.,vk*W/.62); if(sC.y>1.5) cov*=1.-smoothstep(.30,.85,time-sB.z);")
r("float al=mix(blurp,cov,sharp);","if(sC.y>1.5) blurp*=1.-smoothstep(.30,.85,time-sB.z); float al=mix(blurp,cov,sharp);")
r("float sharp=smoothstep(.35,.85,vk);","float sharp=smoothstep(.35,.85,max(vk,1.-smoothstep(1.3,2.2,W)));")
r("if(sC.y>.5){ float f","if(sC.y==1.){ float f")
i=s.index("vec3 sheen(vec3 R){"); j=s.index("void main(){ vec3 E=eye; vec3 w=pC+pR*lp;")
s=s[:i]+"""vec3 sheen(vec3 R){ float a=degrees(atan(R.x,R.y))+R.z*38.; float v=smoothstep(-.25,.1,R.z)*smoothstep(.95,.35,R.z);   // two soft lights standing behind the camera
  return v*dawn*(vec3(.26,.40,1.10)*smoothstep(5.2,4.0,abs(a-152.))*(.55+.45*smoothstep(-5.,5.,a-152.))*1.5+vec3(.75,.12,.70)*smoothstep(1.5,.9,abs(a-142.))*.55+vec3(.15,.55,.80)*smoothstep(3.,1.5,abs(a-100.))*.7); }
"""+s[j:]
r("min(1.,F*1.45+.12)","min(1.,F*1.45+.20)")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("s.loose = np.append((np.isin(nb % 2, [1]) & (rng.random(m) < .92)) | (rng.random(m) < .25), False)              # these come away from the phone, the rest stay on it",
  "s.loose = np.append((s.n2[nb, 1] > .3) | (rng.random(m) < np.where(nb % 3 == 1, .35, .88)), False)              # these come away from the phone and are gone, the rest stay on it")
r("* w ** 1.5 * 2.2 +","* w ** 1.5 * 1.1 +"); r("e = np.where(l > L[:, o::2][:, :q] * .92, e, e * .3)","e = np.where(l > L[:, o::2][:, :q], e, e * .04)")
r('"lines_fall4"','"lines_fall5"')
r("dead = s.tds[:m] <= t; p = r.astype(np.float32); p[:m][dead] = x[dead];","""dead = s.tds[:m] <= t; p = r.astype(np.float32)
        for _ in range(10): x[:, 1:-1] = .25 * x[:, :-2] + .5 * x[:, 1:-1] + .25 * x[:, 2:]
        p[:m][dead] = x[dead];""")
r("(h.b == 24) * 1., h.b,","(h.b == 24) * 1. + h.loose * 2., h.b,")
r("for i in range(24)] + [1.]); bC","for i in range(24)] + [1 + 1.6 * ss(3.5, 3.9, t)]); bC")
open(p,"w").write(s)
