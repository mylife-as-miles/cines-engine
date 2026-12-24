p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
# hit test by the size of a pixel, not by a fixed distance: no more dotted outline
r("for(int i=0;i<44;i++){ h=map(p); if(h<.0006) break; p+=d*h; t+=h; if(p.z<-.05||dot(p,p)>1.6) break; } if(h>.006) discard;",
  "float px=t*1.1/(lens*Hpx); for(int i=0;i<64;i++){ h=map(p); if(h<px*.35) break; p+=d*h*.96; t+=h*.96; if(p.z<-.05||dot(p,p)>1.6) break; } if(h>px*1.2) discard;")
r("float nv=max(0.,dot(n,V)), F=.045+.955*pow(1.-nv,5.);","float nv=max(0.,dot(n,V)), F=min(.62,.045+.955*pow(1.-nv,5.)), edge=smoothstep(.02,.34,nv);")
r("vec3 refl=trace(wp+n*.004,R,id,.006);","vec3 refl=min(trace(wp+n*.004,R,id,mix(.09,.006,edge)),vec3(5.));")
r("  C=back*tr*.95+body;","  C=back*tr*.95*mix(.25,1.,edge)+body*mix(.55,1.,edge);          // glass goes dark at its rim, where the way through is long")
r("C+=col*sm*.9; }","C+=col*sm*.9; float rl=pow(1.-nv,2.6)*(.35+.65*smoothstep(-.4,.7,dot(n.xy,-normalize(d.xy+1e-5))*-1.+.3)); C+=col*dark*rl*gl*.95; }")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("                if not mir: s.ar.use(); s.arT  # the lights in the air go to their own picture, behind the same pawns\n                if not mir: s.ar.color_mask = (True,) * 4; s.ar.clear(0, 0, 0, 0, depth=None) if False else s._wipe()\n",
  "                if not mir: s.ar.use(); s._wipe()  # the lights in the air go to their own picture, behind the same pawns\n")
r("    R = Ring(g); hop = lambda *a: a\n    talk","    R = Ring(g); hop = lambda *a: a\n    talk") if s.count("    R = Ring(g); hop = lambda *a: a\n    talk")==1 else None
s=s.replace("    R = Ring(g); hop = lambda *a: a\n    R = Ring(g); hop = lambda *a: a\n","    R = Ring(g); hop = lambda *a: a\n")
r("gl[1:] *= calm; on =","gl[1:] *= calm; gl[5] += .95 * ss(3.35, 3.95, t); on =")
r("finish=dict(glow=.11, exposure=1.15))","finish=dict(glow=.11, exposure=1.15 + .20 * ss(3.2, 4.0, t)))")
open(p,"w").write(s)
