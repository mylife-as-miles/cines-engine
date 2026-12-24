p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
# sky: turned so that magenta stands behind the ring's left and teal right; broad and smooth, mostly black
i=s.index("  // silk, not smoke"); j=s.index("  if(full>.5&&mir<.5)")
s=s[:i]+"""  // silk, not smoke: a few broad soft veils of gas on black, one brighter river of it across the sky
  vec3 w=d; d.xy=mat2(.77,.64,-.64,.77)*d.xy; vec3 q=d*vec3(.13,.13,.16)+vec3(.13,.37,.71); float a=veil(q.xz+q.y*.8), b=veil(q.yx*1.2-q.z*.9+.3), f=veil(q.zx*1.9+.6+.10*vec2(a,b));
  vec3 ax=normalize(vec3(.52,-.16,.84)); float bd=dot(d,ax)-.10+.42*(a-.5); float band=exp(-bd*bd*13.), side=smoothstep(-.55,.75,dot(d,normalize(vec3(.92,.10,-.22)))+.7*(b-.5));
  vec3 vio=mix(vec3(.115,.010,.400),vec3(.075,.018,.42),cold), tea=mix(vec3(.000,.085,.140),vec3(.000,.120,.20),cold), ros=mix(vec3(.95,.020,.46),vec3(.22,.05,.95),cold);
  float cl=smoothstep(.40,.82,a); vec3 c=vec3(.0003,.0004,.0026)+mix(vio,tea,side)*cl*sqrt(cl)*.70; float rv=smoothstep(.40,.74,f); c+=band*(mix(ros,tea*2.1,smoothstep(.45,.90,side))*(.02+.85*rv*rv)+vio*.26*(1.-.85*side));
  c*=1.-.65*smoothstep(.50,.78,veil(q.yz*2.1+.17)); 
"""+s[j:]
i=s.index("  if(full>.5&&mir<.5)"); j=s.index("  return c*.85; }")
s=s[:i]+s[j:]
r("#ifdef BAKE","""#ifdef STAR
in vec2 uv; out vec4 o; uniform mat3 B2; uniform float lens2;    // a pass of its own: points stay points, whatever the lens is focused on
void main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*(q.x+jit.x)*aspect+upv*(q.y+jit.y)); if(d.z<-.0004){ vec2 p=eye.xy-d.xy*eye.z/d.z; if(length(p)<3.62) discard; } dNext=normalize(B2*vec3((q.x+jit.x)*aspect,q.y+jit.y,lens2));
  vec3 c=vec3(.75,.90,1.5)*stars(d,dNext,34.,.90)+vec3(1.5,.90,1.2)*stars(d.yzx,dNext.yzx,71.,.94)*.8; if(c.b<.002) discard; vec3 g=sky(d,0.); o=vec4(c*(.45+3.*dot(g,vec3(.6,.6,.3))),0.); }
#endif
#ifdef BAKE""")
# caustics: smooth folded curves
i=s.index("float n=textureLod(noiseT,p*.21"); j=s.index("    s+=c*I*(.16+1.15*gl)*dk; } return s; }")
s=s[:i]+"""vec2 wq=p*.13+float(i)*.17; float n=textureLod(noiseT,wq+vec2(time*.005,0.),4.2).r+.45*textureLod(noiseT,wq*2.3+.4-vec2(0.,time*.007),4.4).r-.225; float web=1.-abs(2.*fract(n*2.2)-1.); web=smoothstep(.70,1.,web); I+=web*web*web*exp(-r*r*2.9)*1.1*smoothstep(.30,.5,r);
"""+s[j:]
# light in the glass keeps its colour however strong it is
r("  if(kind==1) body=vec3(.075,.008,.150)","  float bm=max(body.r,max(body.g,body.b))+1e-4; body*=1.45*(1.-exp(-bm/1.45))/bm*(1.-.45*min(col.r,min(col.g,col.b)));\n  if(kind==1) body=vec3(.075,.008,.150)")
r("smoothstep(RD-.05,RD-.005,r)","smoothstep(RD-.05-w,RD-.005,r)")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("(.80, .88, 1.0)])","(.62, .80, 1.0)])")
r('s.sky, s.bake, s.disc, s.pawn, s.arc = s.prog("SKY", z="1."), s.prog("BAKE"),','s.sky, s.star, s.bake, s.disc, s.pawn, s.arc = s.prog("SKY", z="1."), s.prog("STAR", z=".99999"), s.prog("BAKE"),')
r("for k in (s.sky, s.bake, s.disc, s.arc, s.blur, s.join)}","for k in (s.sky, s.star, s.bake, s.disc, s.arc, s.blur, s.join)}")
r("s.put(s.sky, B2=","s.put(s.star, B2=")
r("for p in (s.sky, s.disc, s.pawn, s.arc):","for p in (s.sky, s.star, s.disc, s.pawn, s.arc):",2)
r("fb2.depth_mask = False; s.V[s.arc].render(moderngl.TRIANGLES, 44 * 6, instances=40);","fb2.depth_mask = False; s.V[s.arc].render(moderngl.TRIANGLES, 44 * 6, instances=40)\n                if not mir: s.V[s.star].render(moderngl.TRIANGLES, 3)\n               ")
i=s.index("    ey = Track((0, (-.60, 2.24, .56))"); j=s.index("    roll = Track((0, -9.), (.6, -2.)")
s=s[:i]+"""    ey = Track((0, (-.60, 2.24, .56)), (.45, (-1.00, 1.45, .54)), (.95, (-1.42, .10, .45)), (1.35, (-1.72, -.95, .41)), (1.70, (-2.02, -1.66, .47)), (2.05, (-2.13, -2.62, .74)), (2.5, (-1.62, -3.95, 1.04)), (3.1, (-1.18, -4.62, 1.10)), (dur, (-.62, -4.66, .92)))
    at = Track((0, (.02, 2.60, .46)), (.45, (-.03, 2.52, .47)), (.95, (-.78, 2.50, .46)), (1.35, (-1.38, 1.90, .44)), (1.70, (-1.44, 1.33, .42)), (2.05, (-1.30, .25, .40)), (2.5, (-.34, -.45, .36)), (3.1, (.13, -1.45, .46)), (dur, (-.10, -2.05, .60)))
"""+s[j:]
open(p,"w").write(s)
