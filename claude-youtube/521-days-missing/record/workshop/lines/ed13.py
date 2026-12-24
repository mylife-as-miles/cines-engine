p="gfx3/shaders/lines.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("if(mir>.5) d.z=-d.z; o=vec4(sky(vec3(d.xy,mir>.5?d.z:abs(d.z)),1.),1.); }","if(mir>.5) d.z=-d.z; if(d.z<-.004){ o=vec4(0.,0.,0.,1.); return; } o=vec4(sky(vec3(d.xy,abs(d.z)),1.),1.); }   // below the horizon the water covers it")
r("  for(int k=0;k<3;k++){ float fk=float(k);","  if(d.z<.10) for(int k=0;k<3;k++){ float fk=float(k);")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r('s.nt = g.tex(noise(), "f2", repeat=True)','s.nt = g.tex(noise(), "f2", repeat=True, aniso=1.0)',2)
open(p,"w").write(s)
