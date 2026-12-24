p="gfx3/shaders/lines_panes.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("tP[i].w/(dot(m,m)*7.+.35)","tP[i].w*exp(-dot(m,m)*5.)/(dot(m,m)*22.+.35)")
r("+.10*exp(-q*.14))","+.05*exp(-q*.30))")
r("C+=SIG*g3*(.030+.16*rimI)*(1.-.5*nv);","C=mix(C,SIG*min(g3,3.)*.34,sat(g3*.16)*(.35+.65*rimI));")
r("rf=air(R)*1.6+","rf=air(R)*vec3(.6,1.5,1.6)+")
# her line lands: the light runs down the canyon
r("uniform sampler2D noiseT, backT;","uniform sampler2D noiseT, backT; uniform float hit;")
r("float fog=exp(-max(0.,dist-4.)*.050);","float wv=time<hit?0.:exp(-pow((wp.y-13.-(time-hit)*30.)/7.,2.))*exp(-(time-hit)*.9); c=c*(1.+3.2*wv)+hue*ed*wv*2.5; float fog=exp(-max(0.,dist-4.)*.050*(1.-.45*wv));")
r("c+=vec3(.004,.34,.40)*pow(","float hk=time<hit?0.:exp(-(time-hit)*1.6)*smoothstep(0.,.12,time-hit); c+=vec3(.004,.34,.40)*(1.+2.2*hk)*pow(")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("rad=v[\"rad\"], power=v[\"power\"])","rad=v[\"rad\"], power=v[\"power\"], hit=v[\"hit\"])")
r("rad=.0125, power=","hit=2.38, rad=.0125, power=")
open(p,"w").write(s)
